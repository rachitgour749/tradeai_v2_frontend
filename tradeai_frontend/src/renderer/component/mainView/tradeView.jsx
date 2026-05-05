import { useRouter } from "next/router";
import DashboardActionTable from "../dashboard/dashboardTables/dashboardTablesAction";
import { useGlobalContext } from "../../context/GlobalContext";
import CmdCli from "./cmdCli";
import BasketOrderBase from "../dashboard/watchlist/order/basketOrder/basketOrderBase";
import { useState, useEffect, useRef } from "react";
import { dashboardTabHeader } from "../../APIS/columnConstants";
import SquareOffModal from "../dashboard/dashboardTables/SquareOffModal";
import { getSquareOffExchange } from "../../helpers";
import { Download, Maximize2, RefreshCw } from "lucide-react";
import {
  ExchangeSquareOff,
  OrderType,
  ProductType,
  variety_type,
  warnMessage,
} from "../../constant/constant";
import {
  cancelOrder,
  squareOffOrder,
} from "@services/transactions/transactions.service";
import { toast } from "react-toastify";
import { userValidateSession } from "@services/auth/auth.service";
import MultipleModifyOrderModal from "../dashboard/dashboardTables/MultipleModifyOrderModal";
import CustomOrderConfirmation from "../../layout/CustomOrderConfirmation";
import ConversionOrderModal from "../dashboard/dashboardTables/ConversionOrder";
import CommonConfirmationModal from "../common/CommonConfirmationModal";

const TradeView = ({
  showtable,
  setshowtable,
  tableColumns,
  filteredbody,
  cloneFilteredbody,
  setCloneFilteredbody,
  setFilteredbody,
  isDataLoading,
}) => {
  const {
    setRefreshTokenTable,
    setopenModelFull,
    openModelFull,
    tableDataItem,
    symbolDropdown,
    selectedCheckboxSquareOffHoldings,
    setSelectedCheckboxSquareOffHoldings,
    selectedCheckboxSquareOffNetPositions,
    setSelectedCheckboxSquareOffNetPositions,
    holdingsBulkSquareOff,
    setHoldingsBulkSquareOff,
    setCloneHoldingsBulkSquareOff,
    netPositionsBulkSquareOff,
    setNetPositionsBulkSquareOff,
    setCloneNetPositionsBulkSquareOff,
    holdingsSelectAll,
    setHoldingsSelectAll,
    netPositionsSelectAll,
    setNetPositionsSelectAll,
    modifyOrderData,
    connectToLastClients,
    gridRef,
    fullGridRef,
    cancelOrderData,
    setCancelOrderData,
    setModifyOrderData,
    holdingsFilteredbody,
  } = useGlobalContext();
  const router = useRouter();
  const [showBasket, setShowBasket] = useState(false);
  const [isMount, setIsMount] = useState(false);
  const [toggle, setToggle] = useState(false);
  const [modifyOrdertoggle, setModifyOrderToggle] = useState(false);
  const [cancelOrderToggle, setCancelOrderToggle] = useState(false);
  const [globalExchangeType, setGlobalExchangeType] = useState(false);
  const [conversionOrderToggle, setConversionOrderToggle] = useState(false);
  const [deliveryType, setDeliveryType] = useState("MKT");
  const [isOpen, setIsOpen] = useState(false);

  const navLinkRef = useRef();
  const processRef = useRef(false);

  useEffect(() => {
    if (!isMount) setIsMount(true);
  }, []);

  const globalExchangeHandler = () => {
    setGlobalExchangeType((prev) => !prev);
  };

  ///---- holdings bulk square off handler----///
  const holdingsTableSquareOffHandler = (params) => {
    let payload = {};
    payload[params.data.ClientID] = {
      OrderSide: params?.data?.OrderSide == "SELL" ? "BUY" : "SELL",
      Symbol: params.data.ScripName, //required
      Quantity: +params.data.Quantity, //done
      LimitPrice: 0,
      SLTriggerPrice: 0,
      Exchange:
        getSquareOffExchange(params.data.ExchangeSegment) || !globalExchangeType
          ? ExchangeSquareOff.NSE
          : ExchangeSquareOff.BSE,
      LotSize: 1,
      Scripcode: !globalExchangeType
        ? params.data.ExchangeNSEInstrumentId
        : params.data.ExchangeBSEInstrumentId,
      exchangeNSEInstrumentId: params.data.ExchangeNSEInstrumentId,
      exchangeBSEInstrumentId: params.data.ExchangeBSEInstrumentId,
      // Scripcode: params.data.scrip,
      ProductType: ProductType.NORMAL,
      OrderType: OrderType.MARKET,
      OverNightSL: 0,
    };

    setHoldingsBulkSquareOff((prev) => {
      const isSelected = prev.find((item) => item.rowIndex === params.rowIndex);
      const isUpdatedData = isSelected
        ? prev.filter((item) => item.rowIndex !== params.rowIndex)
        : [...prev, { ...payload, rowIndex: params.rowIndex }];
      setCloneHoldingsBulkSquareOff(isUpdatedData);
      return isUpdatedData;
    });
  };

  ///---- holdings bulk square off handler with Select All----///
  const selectAllholdingsTableSquareOffHandler = (isSelectAllFlag) => {
    const holdingsSelectedAll = isSelectAllFlag
      ? holdingsFilteredbody.map((data, index) => ({
        [data.ClientID]: {
          OrderSide: data?.OrderSide == "SELL" ? "BUY" : "SELL",
          Symbol: data.ScripName, //required
          Quantity: +data.Quantity, //done
          LimitPrice: 0,
          SLTriggerPrice: 0,
          Exchange:
            getSquareOffExchange(data.ExchangeSegment) || !globalExchangeType
              ? ExchangeSquareOff.NSE
              : ExchangeSquareOff.BSE,
          LotSize: 1,
          Scripcode: !globalExchangeType
            ? data.ExchangeNSEInstrumentId
            : data.ExchangeBSEInstrumentId,
          exchangeNSEInstrumentId: data.ExchangeNSEInstrumentId,
          exchangeBSEInstrumentId: data.ExchangeBSEInstrumentId,
          // Scripcode: data.scrip,
          ProductType: ProductType.NORMAL,
          OrderType: OrderType.MARKET,
          OverNightSL: 0,
        },
        rowIndex: index,
      }))
      : [];

    setHoldingsBulkSquareOff(holdingsSelectedAll);
    setCloneHoldingsBulkSquareOff(holdingsSelectedAll);
  };

  ///-- net position bulk square off handler -----///
  const netPositionsTableSquareOffHandler = (params) => {
    let payload = {};
    let symboldata = symbolDropdown || {};
    // let lotsize =
    //   symboldata?.symbolDictionary?.[params?.data?.ExchangeInstrumentId]?.[
    //     "LotSize"
    //   ] || null; //
    let qty = +params.data.Qty < 0 ? -+params.data.Qty : params.data.Qty;
    let lotsize = params.data.LotSize || null;
    let calcQty =
      ["MCXFO"].includes(params.data.ExchangeSegment) &&
        ["IIFLONT"].includes(params.data.Broker)
        ? +params.data.Qty
        : +params.data.Qty / (params.data["LotSize"] || 1);
    let lotsQty = ["NSE", "BSE", "NSECM", "BSECM"].includes(
      params.data.ExchangeSegment
    )
      ? Math.abs(qty)
      : Math.abs(calcQty);

    payload[params.data.ClientID] = {
      OrderSide: params.data.TradeSide == "BUY" ? "SELL" : "BUY",
      Symbol: params.data.Symbol,
      Quantity: qty,
      LimitPrice: 0,
      Broker: params.data.Broker,
      OpenBuyQuantity: params.data?.OpenBuyQuantity,
      OpenSellQuantity: params.data?.OpenSellQuantity,
      BuyAmount: params.data?.BuyAmount,
      SellAmount: params.data?.SellAmount,
      Exchange: getSquareOffExchange(params.data.ExchangeSegment) || "",
      LotSize: lotsize || 1,
      LotsQty: lotsQty,
      Scripcode: +params.data.ExchangeInstrumentId,
      ProductType:
        params?.data?.ProductType == "DELIVERY"
          ? ProductType.NORMAL
          : params?.data?.ProductType == "INTRADAY"
            ? ProductType.INTRA
            : params?.data?.ProductType,
      OrderType: OrderType.MARKET,
      OverNightSL: "OFF",
    };

    setNetPositionsBulkSquareOff((prev) => {
      const isSelected = prev.find((item) => item.rowIndex === params.rowIndex);
      const isUpdatedData = isSelected
        ? prev.filter((item) => item.rowIndex !== params.rowIndex)
        : [...prev, { ...payload, rowIndex: params.rowIndex }];
      setCloneNetPositionsBulkSquareOff(isUpdatedData);
      return isUpdatedData;
    });
  };

  ///-- select All net position bulk square off handler -----///
  const selectAllNetPositionsTableSquareOffHandler = (isSelectAllFlag) => {
    let symboldata = symbolDropdown || {};
    const netPositionsSelectedAll = isSelectAllFlag
      ? filteredbody
        .filter((item) => item.TradeSide !== "-")
        .map((data, index) => ({
          [data.ClientID]: {
            OrderSide: data.TradeSide == "BUY" ? "SELL" : "BUY",
            Symbol: data.Symbol,
            Quantity: +data.Qty < 0 ? -+data.Qty : data.Qty,
            // Quantity: data.Qty,
            LimitPrice: 0,
            SLTriggerPrice: 0,
            Exchange: getSquareOffExchange(data.ExchangeSegment) || "",
            LotSize: data.LotSize,
            Broker: data.Broker,
            OpenBuyQuantity: data?.OpenBuyQuantity,
            OpenSellQuantity: data?.OpenSellQuantity,
            BuyAmount: data?.BuyAmount,
            SellAmount: data?.SellAmount,
            LotsQty: ["NSE", "BSE"].includes(data.ExchangeSegment)
              ? +data.Qty < 0
                ? -+data.Qty
                : data.Qty
              : (["MCXFO"].includes(data.ExchangeSegment) &&
                ["IIFLONT"].includes(data.Broker))
                ? +data.Qty :
                Math.abs(+data.Qty / (data["LotSize"] || 1)),
            // LotSize:
            //   symboldata["symbolDictionary"][data?.ExchangeInstrumentId]?.[
            //     "LotSize"
            //   ] || 1,

            Scripcode: data.ExchangeInstrumentId,
            ProductType:
              data?.ProductType == "DELIVERY"
                ? ProductType.NORMAL
                : ProductType.INTRA,
            OrderType: OrderType.MARKET,
            OverNightSL: "OFF",
          },
          rowIndex: index,
        }))
      : [];

    setNetPositionsBulkSquareOff(netPositionsSelectedAll);
    setCloneNetPositionsBulkSquareOff(netPositionsSelectedAll);
  };

  const dashBoardTabHandler = (tabName) => {
    if (showtable === tabName) return;
    setFilteredbody([]);
    setCloneFilteredbody([]);
    setshowtable(tabName);
  };

  useEffect(() => {
    const handleKeyPress = (event) => {
      if (event.ctrlKey && event.key === "F3") {
        if (navLinkRef.current) {
          navLinkRef.current.click();
          setFilteredbody([]);
          setCloneFilteredbody([]);
          setshowtable("orderbook");
        }
      } else if (event.ctrlKey && event.key === "F6") {
        if (navLinkRef.current) {
          navLinkRef.current.click();
          setFilteredbody([]);
          setCloneFilteredbody([]);
          setshowtable("tradebook");
        }
      } else if (event.key === "F8") {
        if (navLinkRef.current) {
          navLinkRef.current.click();
          setFilteredbody([]);
          setCloneFilteredbody([]);
          setshowtable("netpositions");
        }
      }
    };
    document.addEventListener("keydown", handleKeyPress);
    return () => {
      document.removeEventListener("keydown", handleKeyPress);
    };
  }, [showtable]);

  const bulkCancelHandler = async () => {
    if (processRef.current) return;

    processRef.current = true;

    for (const data of cancelOrderData) {
      let apiBody = {};
      const clientId = data.ClientID;
      const body = {
        BrokerOrderId: data.ID,
        Exchange: data.ExchangeSegment,
        ScripCode: 14894,
        UniqueIdentifier: data.OrderUniqueIdentifier,
      };

      apiBody[clientId] = body;

      try {
        const res = await cancelOrder({
          [data.ClientID]: {
            BrokerOrderId: data.ID,
            Exchange: data.ExchangeSegment,
            ScripCode: 14894,
            UniqueIdentifier: data.OrderUniqueIdentifier,
            Variety: variety_type[data["Variety"]] || "NORMAL",
          },
        });
      } catch (error) {
        console.log("error in cancel order", error);
      }
    }

    setRefreshTokenTable(Math.random());
    processRef.current = false;
    setCancelOrderData([]);
    setModifyOrderData([]);
    setCancelOrderToggle(false);
    toast.success(`All Selected Orders are Cancel Successfully.`);
  };

  const handleSubmit = async () => {
    if (processRef.current) return;
    processRef.current = true;

    const bulkSquareOffData =
      showtable === "holdings"
        ? holdingsBulkSquareOff
        : netPositionsBulkSquareOff;

    const rowIndexesToRemove = [];
    for (let items of bulkSquareOffData) {
      const { rowIndex, ...rest } = items;

      rowIndexesToRemove.push(+rowIndex);
      const clientIdKey = Object.keys(rest)[0];

      if (clientIdKey) {
        const clientData = { ...rest[clientIdKey] };

        if (showtable === "netpositions") {
          // clientData.Quantity = clientData.LotsQty;
          clientData.Quantity = ["MCXFO", "MCX"].includes(clientData.Exchange) &&
            ["IIFLONT", "ZERODHA"].includes(clientData.Broker)
            ? clientData.LotsQty : clientData.LotsQty * clientData.LotSize;
          clientData.LotSize = 1;
          delete clientData.LotsQty;
        } else if (showtable === "holdings") {
          // clientData.Quantity = clientData.LotsQty * clientData.LotSize;
          clientData.Quantity = clientData.Quantity;
          clientData.LotSize = 1;
          delete clientData.LotsQty;
          clientData.OverNightSL = "OFF";
          clientData.OrderType = clientData?.OrderType;
          clientData.Exchange = !globalExchangeType
            ? ExchangeSquareOff.NSE
            : ExchangeSquareOff.BSE;
          clientData.Scripcode = !globalExchangeType
            ? +clientData?.exchangeNSEInstrumentId
            : +clientData?.exchangeBSEInstrumentId;
        }

        try {
          const res = await squareOffOrder({
            [clientIdKey]: { ...clientData },
          });
          if (res?.status === "success") {
            if (showtable === "holdings") {
              setSelectedCheckboxSquareOffHoldings([]);
              setHoldingsBulkSquareOff([]);
              setCloneHoldingsBulkSquareOff([]);
              setDeliveryType("MKT");
              if (holdingsSelectAll) setHoldingsSelectAll(false);
            } else if (showtable === "netpositions") {
              setNetPositionsBulkSquareOff([]);
              setCloneNetPositionsBulkSquareOff([]);
              setSelectedCheckboxSquareOffNetPositions([]);
              if (netPositionsSelectAll) setNetPositionsSelectAll(false);
            }
            toast.success(warnMessage.success_squareoff_message);

          }
        } catch (error) {
          toast.error("Order not placed, Something went wrong!");
        }
      }
    }
    // setFilteredbody((prev) => {
    //   const updatedData = prev.filter(
    //     (_, index) => !rowIndexesToRemove.includes(index)
    //   );
    //   return updatedData;
    // });
    setToggle(false);
    setIsOpen(false);
    processRef.current = false;

    setTimeout(() => {
      setRefreshTokenTable(Math.random());
    }, 2000);
  };

  useEffect(() => {
    // Redundant: Session validation and connection are now managed centrally
    // in GlobalContext to prevent UI lag on every tab switch.
    /*
    let timeoutId;
    (async () => {
      try {
        const [_, sessionResult] = await Promise.all([
          connectToLastClients(),
          userValidateSession(),
        ]);

        if (sessionResult && sessionResult?.status === "error") {
          toast.success(`Your session is expired.`);
          timeoutId = setTimeout(() => {
            router.push("/home");
          }, 800);
        }
      } catch (error) {
        console.log("session error", error);
      }
    })();

    return () => {
      if (timeoutId) {
        clearTimeout(timeoutId);
      }
    };
    */
  }, []);

  const onClientExport = () => {
    const gridApi = openModelFull
      ? fullGridRef.current?.api
      : gridRef.current?.api;

    if (gridApi) {
      gridApi.exportDataAsCsv({ fileName: `${showtable}.csv` });
    } else {
      console.warn("Grid is not ready");
    }
  };

  return (
    <>
      <BasketOrderBase showBasket={showBasket} setShowBasket={setShowBasket} />
      <SquareOffModal
        toggle={toggle}
        setToggle={setToggle}
        isDisabled={processRef.current}
        showtable={showtable}
        deliveryType={deliveryType}
        setDeliveryType={setDeliveryType}
        setIsOpen={setIsOpen}
      />
      <CommonConfirmationModal
        isOpen={isOpen}
        handleClose={() => setIsOpen(false)}
        handleConfirm={handleSubmit}
      />
      <CustomOrderConfirmation
        toggle={cancelOrderToggle}
        setToggle={() => setCancelOrderToggle(false)}
        closeHandler={() => setCancelOrderToggle(false)}
        submitHandler={bulkCancelHandler}
        headerText={`Order Confirmation`}
        subHeaderText={`Please confirm the order by clicking submit button`}
        submitBtnText={`Cancel Orders`}
        cancelBtnText={`Back`}
        isDisabledConfirm={processRef.current}
      />
      <MultipleModifyOrderModal
        toggle={modifyOrdertoggle}
        setToggle={setModifyOrderToggle}
      />
      <ConversionOrderModal
        toggle={conversionOrderToggle}
        setToggle={setConversionOrderToggle}
      />
      <section className="mt-4 overflow-hidden rounded-lg border border-stone-400 bg-white">
        <header className="flex w-full items-center justify-between gap-2 border-b border-stone-400 px-2.5 py-2">
          <nav
            className="flex w-full flex-wrap items-center gap-2"
            aria-label="Dashboard tabs"
          >
              <div className="flex flex-row flex-wrap items-center gap-2">
                {dashboardTabHeader.map(({ id, label, value }) => (
                  <button
                    key={id.toString()}
                    type="button"
                    ref={id === dashboardTabHeader[0]?.id ? navLinkRef : undefined}
                    className={`rounded-[6px] px-3 py-1 text-left font-sans text-sm font-semibold text-[#2C2C2C] transition-colors ${
                      showtable === value
                        ? "bg-[#d0aa7c]/40 border-2 border-[#7e6546] text-[#7e6546]"
                        : "hover:bg-[#d0aa7c]/40"
                    }`}
                    onClick={() => dashBoardTabHandler(value)}
                  >
                    {label}
                  </button>
                ))}
              </div>
              {((showtable === "holdings" &&
                !!selectedCheckboxSquareOffHoldings.length) ||
                (showtable === "netpositions" &&
                  !!selectedCheckboxSquareOffNetPositions.length)) && (
                <button
                  type="button"
                  className="primary-button border-radius-8 ml-[70px] w-28 rounded-lg py-2 text-sm font-medium"
                  onClick={() => setToggle(true)}
                >
                  Square Off
                </button>
              )}
              {showtable === "netpositions" &&
                !!selectedCheckboxSquareOffNetPositions.length && (
                  <button
                    type="button"
                    className="primary-button border-radius-8 ml-5 w-28 rounded-lg py-2 text-sm font-medium"
                    onClick={() => setConversionOrderToggle(true)}
                  >
                    Change position
                  </button>
                )}
              {showtable === "holdings" && (
                <div
                  className="column-gap-10 mx-5 flex w-[130px] flex-row items-center justify-around border-2 border-[#7e6546] bg-[#7e6546]/20 py-1 px-2 rounded-[6px]"
                >
                  <span
                    className={`text-sm font-bold transition-colors duration-300 ${!globalExchangeType ? "text-wealth-800" : "text-gray-500"}`}>
                    NSE
                  </span>
                  <input
                    type="checkbox"
                    role="switch"
                    aria-checked={globalExchangeType}
                    className="exch_switch accent-[#7e6546] h-5 w-9 cursor-pointer rounded-full"
                    checked={globalExchangeType}
                    onChange={globalExchangeHandler}
                  />
                  <span
                    className={`text-sm font-bold transition-colors duration-300 ${globalExchangeType ? "text-wealth-800" : "text-gray-400"}`}
                  >
                    BSE
                  </span>
                </div>
              )}
              {showtable === "orderbook" &&
                !!cancelOrderData.length &&
                !!modifyOrderData.length && (
                  <>
                    <button
                      type="button"
                      className="primary-button border-radius-8 ml-[70px] w-28 rounded-lg py-2 text-sm font-medium"
                      onClick={() => setModifyOrderToggle(true)}
                    >
                      Modify Order
                    </button>
                    <button
                      type="button"
                      className="primary-button border-radius-8 ml-2.5 w-28 rounded-lg py-2 text-sm font-medium"
                      onClick={() => setCancelOrderToggle(true)}
                    >
                      Cancel Order
                    </button>
                  </>
                )}
          </nav>
          <div className="flex flex-row items-center justify-end gap-2">
            {!!filteredbody?.length && (
              <button
                type="button"
                className="inline-flex h-8 w-8 items-center justify-center rounded-md border border-stone-300 text-stone-600 transition hover:bg-stone-100"
                title="Download data"
                onClick={() => onClientExport(showtable)}
              >
                <Download size={16} />
              </button>
            )}
            <button
              type="button"
              className="inline-flex h-8 w-8 items-center justify-center rounded-md border border-stone-300 text-stone-600 transition hover:bg-stone-100"
              title="Expand"
              onClick={() => {
                setopenModelFull(!openModelFull);
              }}
            >
              <Maximize2 size={16} />
            </button>
            <button
              type="button"
              className="inline-flex h-8 w-8 items-center justify-center rounded-md border border-stone-300 text-stone-600 transition hover:bg-stone-100"
              title="Refresh"
              onClick={() => {
                setRefreshTokenTable(Math.random());
              }}
            >
              <RefreshCw size={16} />
            </button>
          </div>
        </header>
        <div className="p-2">
          {showtable !== "cli" && showtable !== "basket" ? (
            <DashboardActionTable
              tableColumns={tableColumns}
              filteredbody={filteredbody || []}
              cloneFilteredbody={cloneFilteredbody || []}
              setFilteredbody={setFilteredbody}
              showtable={showtable}
              isDataLoading={isDataLoading}
              onClientExport={onClientExport}
              selectedCheckboxSquareOffHoldings={
                selectedCheckboxSquareOffHoldings
              }
              setSelectedCheckboxSquareOffHoldings={
                setSelectedCheckboxSquareOffHoldings
              }
              selectedCheckboxSquareOffNetPositions={
                selectedCheckboxSquareOffNetPositions
              }
              setSelectedCheckboxSquareOffNetPositions={
                setSelectedCheckboxSquareOffNetPositions
              }
              holdingsTableSquareOffHandler={holdingsTableSquareOffHandler}
              selectAllholdingsTableSquareOffHandler={
                selectAllholdingsTableSquareOffHandler
              }
              netPositionsTableSquareOffHandler={
                netPositionsTableSquareOffHandler
              }
              selectAllNetPositionsTableSquareOffHandler={
                selectAllNetPositionsTableSquareOffHandler
              }
              holdingsSelectAll={holdingsSelectAll}
              setHoldingsSelectAll={setHoldingsSelectAll}
              netPositionsSelectAll={netPositionsSelectAll}
              setNetPositionsSelectAll={setNetPositionsSelectAll}
              globalExchangeType={globalExchangeType}
            />
          ) : (
            <CmdCli />
          )}
        </div>
      </section>
    </>
  );
};

export default TradeView;

