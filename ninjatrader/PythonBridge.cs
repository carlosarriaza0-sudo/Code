// PythonBridge — TraderForge <-> NinjaTrader 8 order bridge (real bracket orders)
//
// WHAT IT DOES:
//   Polls a folder for pending_order.json (written by TraderForge). When it sees one,
//   it places a REAL order on your connected NT8 account: a market entry plus an OCO
//   stop and OCO target (so stop/target are real exchange orders that manage the trade
//   even if your PC or TraderForge goes down). Writes result.json back as an ack.
//
// HOW TO INSTALL (one time):
//   1. NinjaTrader 8 -> New -> NinjaScript Editor.
//   2. Right-click "Strategies" -> New Strategy (or open this file), paste this code,
//      name it PythonBridge, press F5 to compile.
//   3. Open a chart of your instrument (e.g. MES) on your connected account.
//      Chart -> Strategies -> add "PythonBridge".
//   4. In its parameters set "OrderFolder" to the SAME folder TraderForge uses
//      (your config execution.orders_dir, as an ABSOLUTE path). Enable the strategy.
//
// SAFETY: rejects any entry older than 15s (stale-order guard) so a queued/old order
// can never fire naked. CLOSE (flatten) is always allowed.

#region Using declarations
using System;
using System.IO;
using System.Timers;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Strategies;
#endregion

namespace NinjaTrader.NinjaScript.Strategies
{
    public class PythonBridge : Strategy
    {
        private string pendingFile;
        private string resultFile;
        private System.Timers.Timer pollTimer;

        private Order stopOrder   = null;
        private Order targetOrder = null;

        [NinjaScriptProperty]
        [Display(Name = "OrderFolder", Description = "Absolute path TraderForge writes orders to (execution.orders_dir)", Order = 1, GroupName = "Parameters")]
        public string OrderFolder { get; set; }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description  = "TraderForge PythonBridge - real bracket orders";
                Name         = "PythonBridge";
                Calculate    = Calculate.OnEachTick;
                IsUnmanaged  = true;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds    = 30;
                // Default folder if you leave the parameter blank:
                OrderFolder  = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),
                    "TraderForge", "orders");
            }
            else if (State == State.DataLoaded)
            {
                if (string.IsNullOrWhiteSpace(OrderFolder))
                    OrderFolder = Path.Combine(
                        Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),
                        "TraderForge", "orders");
                if (!Directory.Exists(OrderFolder))
                    Directory.CreateDirectory(OrderFolder);
                pendingFile = Path.Combine(OrderFolder, "pending_order.json");
                resultFile  = Path.Combine(OrderFolder, "result.json");

                pollTimer           = new System.Timers.Timer(1000);
                pollTimer.Elapsed  += OnTimerElapsed;
                pollTimer.AutoReset = true;
                pollTimer.Start();
            }
            else if (State == State.Terminated)
            {
                if (pollTimer != null) { pollTimer.Stop(); pollTimer.Dispose(); pollTimer = null; }
            }
        }

        private void OnTimerElapsed(object sender, ElapsedEventArgs e)
        {
            if (State != State.Realtime) return;
            if (!File.Exists(pendingFile)) return;
            string json;
            try { json = File.ReadAllText(pendingFile); File.Delete(pendingFile); }
            catch { return; }
            TriggerCustomEvent(o => PlaceFromJson(json), null);
        }

        private void PlaceFromJson(string json)
        {
            try
            {
                string direction = GetJsonValue(json, "direction").ToUpper();

                // ── STALE-ORDER AGE GATE ─────────────────────────────────────────
                // An entry older than 15s is refused so a queued/old order can never
                // fire naked. CLOSE is exempt (flattening is always safe).
                if (direction != "CLOSE")
                {
                    long createdEpoch = long.TryParse(GetJsonValue(json, "created_epoch"), out long ce) ? ce : 0;
                    long nowEpoch = (long)(DateTime.UtcNow - new DateTime(1970, 1, 1, 0, 0, 0, DateTimeKind.Utc)).TotalSeconds;
                    long ageSec = nowEpoch - createdEpoch;
                    const long MAX_ORDER_AGE_SEC = 15;
                    if (createdEpoch == 0 || ageSec > MAX_ORDER_AGE_SEC)
                    {
                        WriteResult("rejected_stale", direction, 0, 0, 0);
                        Print("PythonBridge: REJECTED stale order (age " + ageSec + "s).");
                        return;
                    }
                }

                int quantity    = int.TryParse(GetJsonValue(json, "qty"),          out int q)  && q  > 0 ? q  : 1;
                int stopTicks   = int.TryParse(GetJsonValue(json, "stop_ticks"),   out int st) && st > 0 ? st : 80;
                int targetTicks = int.TryParse(GetJsonValue(json, "target_ticks"), out int tt) && tt > 0 ? tt : 200;

                double tick     = Instrument.MasterInstrument.TickSize;
                double stopDist  = stopTicks   * tick;
                double targDist  = targetTicks * tick;
                string oco       = "OCO" + DateTime.UtcNow.Ticks.ToString();  // unique OCO per trade

                if (direction == "CLOSE")
                {
                    if (stopOrder   != null && stopOrder.OrderState   == OrderState.Working) CancelOrder(stopOrder);
                    if (targetOrder != null && targetOrder.OrderState == OrderState.Working) CancelOrder(targetOrder);
                    stopOrder = targetOrder = null;
                    if (Position.MarketPosition == MarketPosition.Long)
                        SubmitOrderUnmanaged(0, OrderAction.Sell,       OrderType.Market, Position.Quantity, 0, 0, "", "PBClose");
                    else if (Position.MarketPosition == MarketPosition.Short)
                        SubmitOrderUnmanaged(0, OrderAction.BuyToCover, OrderType.Market, Position.Quantity, 0, 0, "", "PBClose");
                    WriteResult("closed", "CLOSE", 0, 0, 0);
                    return;
                }

                if (direction == "LONG")
                {
                    double stopPrice = Math.Round(GetCurrentAsk() - stopDist, 2);
                    double targPrice = Math.Round(GetCurrentAsk() + targDist, 2);
                    // Entry is NOT in the OCO — a filled OCO member auto-cancels the others,
                    // which would kill the entry's own stop/target. Only stop+target share the OCO.
                    SubmitOrderUnmanaged(0, OrderAction.Buy,  OrderType.Market,     quantity, 0,         0,         "",  "PBEntry");
                    stopOrder   = SubmitOrderUnmanaged(0, OrderAction.Sell, OrderType.StopMarket, quantity, 0,         stopPrice, oco, "PBStop");
                    targetOrder = SubmitOrderUnmanaged(0, OrderAction.Sell, OrderType.Limit,      quantity, targPrice, 0,         oco, "PBTarget");
                    WriteResult("submitted", "LONG", quantity, stopTicks, targetTicks);
                }
                else if (direction == "SHORT")
                {
                    double stopPrice = Math.Round(GetCurrentBid() + stopDist, 2);
                    double targPrice = Math.Round(GetCurrentBid() - targDist, 2);
                    SubmitOrderUnmanaged(0, OrderAction.SellShort,  OrderType.Market,     quantity, 0,         0,         "",  "PBEntry");
                    stopOrder   = SubmitOrderUnmanaged(0, OrderAction.BuyToCover, OrderType.StopMarket, quantity, 0,         stopPrice, oco, "PBStop");
                    targetOrder = SubmitOrderUnmanaged(0, OrderAction.BuyToCover, OrderType.Limit,      quantity, targPrice, 0,         oco, "PBTarget");
                    WriteResult("submitted", "SHORT", quantity, stopTicks, targetTicks);
                }
            }
            catch (Exception ex)
            {
                try { File.WriteAllText(resultFile, "{\"status\":\"error\",\"message\":\"" + ex.Message.Replace("\"", "'") + "\"}"); } catch {}
                Print("PythonBridge ERROR: " + ex.Message);
            }
        }

        private void WriteResult(string status, string direction, int qty, int stopTicks, int targetTicks)
        {
            try
            {
                string r = "{\"status\":\"" + status + "\",\"direction\":\"" + direction +
                    "\",\"qty\":" + qty + ",\"stop_ticks\":" + stopTicks +
                    ",\"target_ticks\":" + targetTicks +
                    ",\"time\":\"" + DateTime.Now.ToString("HH:mm:ss") + "\"}";
                File.WriteAllText(resultFile, r);
            }
            catch {}
        }

        private string GetJsonValue(string json, string key)
        {
            string search = "\"" + key + "\"";
            int idx = json.IndexOf(search);
            if (idx < 0) return "";
            int colon = json.IndexOf(':', idx);
            if (colon < 0) return "";
            int i = colon + 1;
            while (i < json.Length && json[i] == ' ') i++;
            if (i >= json.Length) return "";
            if (json[i] == '"')
            {
                int s = i + 1, e = json.IndexOf('"', s);
                return e < 0 ? "" : json.Substring(s, e - s);
            }
            int s2 = i, e2 = s2;
            while (e2 < json.Length && (char.IsDigit(json[e2]) || json[e2] == '.' || json[e2] == '-')) e2++;
            return json.Substring(s2, e2 - s2);
        }

        protected override void OnBarUpdate() {}
    }
}
