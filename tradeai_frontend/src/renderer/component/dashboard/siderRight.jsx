import { useRouter } from "next/router";
import { useState, useEffect, memo } from "react";

import WatchListHeader from "./watchlist/crudWatchlist/createDeleteWatchlist";
import { useGlobalContext } from "../../context/GlobalContext";
import PlaceOrderModal from "./watchlist/order/orderComponents/orderStatusModal";
import StepOrderPlaceModal from "./watchlist/order/orderComponents/stepOrderPlaceModal";
import AgGridwatchlist from "./watchlist/crudWatchlist/agGridwatchlist";
import electron from "electron";

const ipcRenderer = electron.ipcRenderer || false;

function SiderRight(props) {
  const {
    watchlistSelectedValue,
    watchlists,
    setWatchlists,
    watchlistSymbols,
    selectedWatchlist,
    setSelectedWatchlist,
    loadSymbols,
    setLoadSymbols,
    reqShares,
    apiBody,
    setSelectedSymbol,
    setStepOrderVisible,
    setSingleLtp,
    setSymbolApi,
    setPlaceOrderVisible,
  } = useGlobalContext();

  const [successClient, setSuccessClients] = useState([]); //array of clients whose order was requested successfully from place Order screen
  const [failClient, setFailClients] = useState([]); //array of clients whose order request was unsuccessful
  const [orderReqStatusMessage, setOrderReqStatusMessage] = useState("");
  const [orderStat, setOrderStat] = useState(false); //shows order status of place order api
  const [orderStatVisible, setOrderStatVisible] = useState(false); //modal for showing order status after placing the order
  const router = useRouter();
  const [buySell, setBuySell] = useState(true);

  useEffect(() => {
    ipcRenderer.on("shortcut_keys", (event, data) => {
      if (data === "F2") {
        setBuySell(false);
        apiBody.current = {
          ...apiBody.current,
          BuySell: "S",
        };
        setPlaceOrderVisible(true);
      } else if (data === "F1") {
        setBuySell(true);
        apiBody.current = { ...apiBody.current, BuySell: "B" };
        setPlaceOrderVisible(true);
        router.push("/cash&equity");
      }
    });
  }, []);

  return (
    <>
      <aside
        className={`fixed right-0 top-[120px] z-30 h-[calc(100vh-170px)] w-[450px] rounded-l-xl border border-stone-200 bg-white shadow-md transition-transform duration-300 ease-in-out ${
          props.collapsed ? "translate-x-0" : "translate-x-full"
        }`}
      >
        <div className="flex h-full flex-col overflow-hidden">
          <div className="flex items-center justify-between px-2 py-2">
            <button
              type="button"
              onClick={() => props?.setCollapsed(!props?.collapsed)}
              className="rounded-md p-1 hover:bg-slate-100"
              aria-label={props.collapsed ? "Collapse watchlist sidebar" : "Expand watchlist sidebar"}
            >
              <img src="../images/arrow.svg" width={30} alt="" />
            </button>
            <WatchListHeader
              watchlistSymbols={watchlistSymbols}
              setSelectedWatchlist={setSelectedWatchlist}
            />
          </div>
          <div className="min-h-0 flex-1 overflow-hidden px-2 pb-2">
            <AgGridwatchlist
              shares={reqShares}
              setStepOrderVisible={setStepOrderVisible}
              setBuySell={setBuySell}
              apiBody={apiBody}
              setSelectedSymbol={setSelectedSymbol}
              setSingleLtp={setSingleLtp}
              watchlists={watchlists}
              setWatchlists={setWatchlists}
              selectedWatchlist={selectedWatchlist}
              setSelectedWatchlist={setSelectedWatchlist}
              loadSymbols={loadSymbols}
              setLoadSymbols={setLoadSymbols}
              watchlistSelectedValue={watchlistSelectedValue}
              watchlistSymbols={watchlistSymbols}
              setSymbolApi={setSymbolApi}
              setPlaceOrderVisible={setPlaceOrderVisible}
            />
          </div>
        </div>
      </aside>

      {/* <PlaceOrder
        placeOrderVisible={placeOrderVisible}
        setPlaceOrderVisible={setPlaceOrderVisible}
        buySell={buySell}
        setBuySell={setBuySell}
        // shares={shares}
        apiBody={apiBody}
        setOrderStatVisible={setOrderStatVisible}
        setOrderStat={setOrderStat}
        setSuccessClients={setSuccessClients}
        setFailClients={setFailClients}
        setOrderReqStatusMessage={setOrderReqStatusMessage}
        loadSymbols={loadSymbols}
      /> */}
      <PlaceOrderModal
        orderStat={orderStat}
        orderStatVisible={orderStatVisible}
        setOrderStatVisible={setOrderStatVisible}
        successClient={successClient}
        failClient={failClient}
        orderReqStatusMessage={orderReqStatusMessage}
      />
      <StepOrderPlaceModal
        setPlaceOrderVisible={setPlaceOrderVisible}
        apiBody={apiBody}
      />
    </>
  );
}

export default memo(SiderRight);

