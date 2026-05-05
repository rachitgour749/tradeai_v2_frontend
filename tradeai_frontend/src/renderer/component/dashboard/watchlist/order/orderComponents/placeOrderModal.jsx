import SymbolCard from "../../../indicator/symbolCard";
import { useEffect, useCallback, useState, useMemo, useRef } from "react";
import { useGlobalContext } from "../../../../../context/GlobalContext";
import { blockInvalidChar } from "./blockInputChars";
import { AgGridReact } from "ag-grid-react";
import classes from "./helpers/placeOrderModal.module.css";
import ClientOrder from "../clients/ClientOrder";
import GroupOrder from "../groups/GroupOrder";
import "ag-grid-community/styles/ag-grid.css";
import "ag-grid-community/styles/ag-theme-balham.css";
import { useRouter } from "next/router";
import TopRightNavigationButton from "../../../../common/TopRightNavigationButton";
import { placeOrder as placeOrder_api } from "@services/transactions/transactions.service";
import { scripBook, client } from "@services/serviceEndpoints";
import { axiosInstance } from "@services/axios.config";
import { liveDataParam, warnMessage } from "../../../../../constant/constant";
import { numberFormatter } from "../../../../../helpers";
import CustomSelect from "../../../../../layout/customSelect";
import CustomConfirmationModel from "../../../../../layout/CustomConfirmation";
import { getBrokerMarginHandler } from "@services/transactions/transactions.service";

const customStyles = {
  control: (provided) => ({
    ...provided,
    backgroundColor: "#fff",
    width: "270px",
  }),
  menu: (provided) => ({
    ...provided,
    width: "fit-content",
    minWidth: "270px",
    overflowY: "visible",
    maxHeight: "none",
  }),
  menuList: (provided) => ({
    ...provided,
    width: "fit-content",
    minWidth: "270px",
    overflowY: "auto",
  }),
  option: (provided) => ({
    ...provided,
    fontSize: "13px",
    backgroundColor: "#fff",
    color: "black",
  }),
};

const PlaceOrder = ({
  setPlaceOrderVisible,
  buySell,
  setBuySell,
  apiBody,
  setOrderStatVisible,
  setOrderStat,
  setSuccessClients,
  setFailClients,
  setOrderReqStatusMessage,
  state,
}) => {
  const {
    selectedSymbol,
    setSelectedSymbol,
    selectedValueSymbol,
    setSingleLtp,
    switch_GpCl,
    clients,
    getClientsIds,
    setSymbolApi,
    clientInputList,
    setClientInputList,
    groupInputList,
    setGroupInputList,
    setRefreshToken,
    allSymbols,
    setRefreshTokenTable,
    cashSymbol,
    qty,
    setQty,
    setCashSymbol,
    group_Clients,
    registerSymbolForLiveData,
    liveData,
    setEquityQty,
  } = useGlobalContext();
  const [activeTabs, setActiveTabs] = useState(false); //for activating tabs between cash & fno
  const router = useRouter();
  const [groupData, setGroupData] = useState([]);
  const [deliveryType, setDeliveryType] = useState("MKT");
  const [exchange, setExchange] = useState("NSE");
  const [exchangeSegment, setExchangeSegment] = useState("CM");
  const [product, setProduct] = useState("NRML");
  //to check validity for placing order
  const [checkValid, setCheckValid] = useState(false);
  const [isValid, setIsValid] = useState(false);
  const [selectedOption, setSelectedOption] = useState(new Set(["Equity"]));
  const [confirmationToggle, setConfirmationToggle] = useState(false);
  //for uppercircuit and lower circuit data
  const [inputValue, setInputValue] = useState("");
  const [searchValue, setSearchValue] = useState("");
  const [leverageData, setleverageData] = useState({
    broker: "",
    margin: "4",
    finalmargin: 0
  });
  const [isChecked, setChecked] = useState(false);

  const processRef = useRef(false);

  //states for symbol check
  // const [symbolChoosen, setSymbolChoosen] = useState(false)

  const [navtabs, setNavtabs] = useState(true);
  const [selectedStockLiveData, setSelectedStockLiveData] =
    useState(liveDataParam);
  const [bidAskRowData, setBidAskRowData] = useState([]);
  //memo for selected option, equity or options
  const gridRefBidAsk = useRef();
  const handleToggle = () => setChecked(!isChecked);

  useEffect(() => {
    // returning to default settings ones the buy or sell option switches
    setDeliveryType("MKT");
    setExchange(
      apiBody.current.Exchange === "B" || apiBody.current.Exchange === "BSE"
        ? "BSE"
        : "NSE"
    );
    setExchangeSegment("CM");
    setProduct("NRML");
    setIsValid(false);
  }, [buySell]);

  //when some symbol is selected from drop down
  useEffect(() => {
    setCheckValid(!checkValid);
    const getLtp = async () => {
      gridRefBidAsk?.current?.api?.setRowData([]);
      setSelectedStockLiveData({});
      if (selectedValueSymbol !== "Symbol") {
        let data = [
          {
            value: apiBody.current.sym,
            Scripcode: apiBody.current.Scripcode,
            Exch: apiBody.current.Exchange,
            ExchType: "CASH",
          },
        ];
        registerSymbolForLiveData("register", data, true);
      }
    };
    getLtp();
  }, [apiBody.current.Scripcode]); /// to prevent if user select same symbol again
  // }, [selectedSymbol]);


  useEffect(() => {
    getClientsIds();
    console.log("apiBody.current.Scripcode", apiBody.current.Scripcode)
    if (liveData[apiBody.current.Scripcode]) {
      setSingleLtp(liveData[apiBody.current.Scripcode]?.LTP);
      setSelectedStockLiveData(liveData[apiBody.current.Scripcode]);
      gridRefBidAsk?.current?.api?.setRowData(
        liveData[apiBody.current.Scripcode]?.BidAsk
      );
    }
  }, [liveData[apiBody.current.Scripcode]?.LTP]);


  const checkOrderType = (price, slPrice) => {
    if (deliveryType == "MKT") {
      //marketorder
      // return price == 0 && slPrice == 0;
      return true;
    } else if (deliveryType == "SL") {
      //stoplimit
      return price > 0 && slPrice > 0;
    } else if (deliveryType == "SM") {
      if (buySell === true && slPrice >= selectedStockLiveData?.LTP) {
        return true;
      } else if (buySell === false && slPrice <= selectedStockLiveData?.LTP) {
        return true;
      } else {
        return false;
      }
    } else if (deliveryType == "Lim") {
      //limit order
      // return price > 0 && slPrice == 0;
      return price > 0;
    }
  };
  //to check if order is valid or not
  useEffect(() => {
    const symbol = apiBody.current["sym"];
    const price = apiBody.current["price"];
    const slPrice = apiBody.current["sl_price"];
    //To set exchange on change of stock
    if (apiBody.current.Exchange)
      setExchange(
        apiBody.current.Exchange === "B" || apiBody.current.Exchange === "BSE"
          ? "BSE"
          : "NSE"
      );

    if (
      (symbol && clientInputList && switch_GpCl == "client") ||
      (symbol && groupInputList?.length && switch_GpCl == "group")
    ) {
      let result1 = true;
      if (switch_GpCl == "client") {
        result1 = clientInputList.every((item) => {
          const price = selectedStockLiveData
            ? Number(selectedStockLiveData?.LTP)
            : 1;
          const qty = item["Quantity"];
          const margin = item["CashMargin"];
          return qty * price <= margin && qty > 0;
        });
      } else {
        result1 = apiBody.current;
      }
      const result2 = checkOrderType(price, slPrice);

      const result = result1 && result2;
      if (result) {
        setIsValid(true);
      } else {
        setIsValid(false);
      }
    } else {
      setIsValid(false);
    }
  }, [checkValid]);

  useEffect(() => {
    if (!state || !apiBody.current) return;

    const exchange = apiBody.current.Exchange?.toUpperCase();
    setExchange(exchange === "B" || exchange === "BSE" ? "BSE" : "NSE");
  }, [state, apiBody.current?.Exchange]);

  // Limit the input length to 5 characters
  const handleChange = (event) => {
    const newValue = event.target.value.slice(0, 5);
    setInputValue(newValue);
  };

  //--------------------------------------------------------------------
  const closeHandler = () => {
    setSelectedSymbol(new Set(["Symbol"]));
    setSelectedOption(new Set(["Equity"]));
    setPlaceOrderVisible(false);
    setSingleLtp(null); //setting shares to null otherwise it will throw error
    apiBody.current = {
      ...apiBody.current,
      sym: null,
      disclose_qty: null,
      price: 0,
      intraday: false,
      sl_price: 0,
      exch: null,
      exch_id: null,
      LotSize: null,
      Scripcode: null,
      clients: [],
    };
    clients.current["selectedClients"].forEach((clientId) => {
      if (clients.current.data[clientId]) {
        clients.current.data[clientId].Quantity = 1; // Update Quantity for read cache to newone again
      }
    });
    setGroupInputList([]);
    setOrderStat(true);
    setExchange("NSE");
    setExchangeSegment("CM");
    setProduct("NRML");
    setDeliveryType("MKT");
    setClientInputList(null);
    clients.current["selectedClients"] = [];
    setIsValid(false);
  };

  useEffect(() => {
    return () => {
      setQty(0); //
    };
  }, []);

  //setting input for apibody
  const setInputApi = (field, type, value) => {
    if (type == "number") {
      apiBody.current[field] = Number(value);
    } else if (type == "string") {
      apiBody.current[field] = String(value);
    } else if (type == "float") {
      apiBody.current[field] = float(value);
    } else if (type == "boolean") {
      apiBody.current[field] = value;
    }
    // setCheckValid(!checkValid);
  };

  //converting the apibody
  const convertApiBody = (oldApiBody) => {
    const newApiBody = {};
    const orderType = () => {
      if (oldApiBody.sl_price > 0 && oldApiBody.price > 0) {
        return "STOPLIMIT";
      } else if (oldApiBody.sl_price == 0 && oldApiBody.price > 0) {
        return "LIMIT";
      } else if (oldApiBody.sl_price > 0 && oldApiBody.price == 0) {
        return "STOPMARKET";
      } else {
        return "MARKET";
      }
    };

    oldApiBody.clients.forEach((item) => {
      let clientId = Object.keys(item)[0];

      let qty = item[clientId];

      newApiBody[clientId] = {
        OrderSide: buySell ? "BUY" : "SELL",
        // OrderSide: oldApiBody["BuySell"] == "B" ? "BUY" : "SELL",
        Symbol: oldApiBody.sym,
        LimitPrice: oldApiBody.price,
        SLTriggerPrice: oldApiBody.sl_price,
        Exchange: exchange == "NSE" ? "NSECM" : "BSECM",
        LotSize: oldApiBody.LotSize || 1,
        Scripcode: oldApiBody.Scripcode,
        Quantity: qty,
        OverNightSL:
          isChecked === false ? "OFF" : isChecked === true ? "ON" : "",
        ProductType: product,
        OrderType: orderType(),
      };
    });

    return newApiBody;
  };

  //function to call ipc and api to place order
  const placeOrder = async () => {
    if (processRef.current) return;
    processRef.current = true;
    setConfirmationToggle(false);
    setOrderStatVisible(true);
    setOrderStat(true);
    setCashSymbol({});
    var clData = [];
    let clientOrders = {};

    if (switch_GpCl == "client") {
      clData = clientInputList;
      clientOrders = clData?.map((item) => {
        var temp = {};
        temp[item["ClientId"]] = Number(item["Quantity"]);
        return temp;
      });
    } else if (switch_GpCl == "group") {
      clData = groupData;
      clientOrders = clData?.map((item) => {
        var temp = {};
        temp[item["client_code"]] =
          item["shares_qty_with_invested"] === "NA" ||
            !item["shares_qty_with_invested"]
            ? 0
            : Number(item["shares_qty_with_invested"]);
        return temp;
      });
    }

    //setting clients and their respective quantity for placing orders

    apiBody.current = {
      ...apiBody.current,
      intraday: deliveryType == "INT",
      exch: exchange,
      exchSgmt: exchangeSegment,
      product: product,
      OverNightSL: isChecked === false ? "OFF" : isChecked === true ? "ON" : "",
      ...{ clients: clientOrders },
    };
    //making price and sl price to 0 on intraday
    if (deliveryType == "MKT") {
      apiBody.current = {
        ...apiBody.current,
        price: 0,
        sl_price: 0,
      };
    }

    if (deliveryType == "SM") {
      apiBody.current = {
        ...apiBody.current,
        price: 0,
      };
    }

    if (deliveryType == "Lim") {
      apiBody.current = {
        ...apiBody.current,
        sl_price: 0,
      };
    }
    var requiredApiBody = convertApiBody(apiBody.current);

    /// ---- update the ApiBody for which client have quantity zero. ----- ///

    const filteredrequiredApiBody = Object.fromEntries(
      Object.entries(requiredApiBody).filter(
        ([key, value]) => value.Quantity !== 0
      )
    );

    try {
      // const result = await ipcRenderer.invoke("ipc-placeOrder", ipcReqBody);
      const result = await placeOrder_api(filteredrequiredApiBody, "apiToken");

      if (result?.status === "success") {
        const statusCollectionArray = [];
        const failOrderClients = [];
        const successOrderClients = statusCollectionArray;
        setBuySell(true);
        setClientInputList(null);
        clients.current["selectedClients"].forEach((clientId) => {
          if (clients.current.data[clientId]) {
            clients.current.data[clientId].Quantity = 1; // Update Quantity for read cache to newone again
          }
        });
        const keys = result?.data.map((obj) => Object.keys(obj)).flat();
        // setOrderReqStatusMessage(
        //   `Order placed ${statusCollectionArray} and Order Request failed for ${
        //     failOrderClients.length === 0 ? "0" : ""
        //   } clients ${failOrderClients.length !== 0 ? failOrderClients : ""}`
        // );
        setOrderReqStatusMessage(warnMessage.success_order_message);
        setSuccessClients(successOrderClients);
        setFailClients(failOrderClients);
        setRefreshTokenTable(Math.random());
      }
    } catch (error) {
      console.log("error in place order equity", error);
      // setOrderReqStatusMessage(`Order rejected`);
    } finally {
      setTimeout(() => {
        setOrderReqStatusMessage(warnMessage.success_order_message);
      }, 1500);
    }

    console.log("selected stock live data", selectedStockLiveData)

    setRefreshToken(Math.random());
    // setOrderStat(false);
    closeHandler();
    processRef.current = false;
  };

  var columns = [
    { headerName: "S.No.", field: "sno", width: 90, hide: true }, // Adjust column width as needed
    { headerName: "Bid QTY", field: "BidQty", flex: 1 }, // Adjust column width as needed
    { headerName: "Bid Rate", field: "BidRate", flex: 1 }, // Adjust column width as needed
    { headerName: "Ask QTY", field: "OfferQty", flex: 1 }, // Adjust column width as needed
    { headerName: "Ask Rate", field: "OfferRate", flex: 1 }, // Adjust column width as needed
  ];
  const colorGrid = "#F7F7F7";
  const placeOrderBtnTone = buySell
    ? "bg-green-600 hover:bg-green-700 border-green-700"
    : "bg-red-600 hover:bg-red-700 border-red-600";
  const modalheight = selectedStockLiveData ? "13rem" : "8rem";
  const radioLabelCls = `inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-slate-300 bg-white px-2 py-1 text-xs font-medium text-slate-800 ${classes.radio}`;

  // const validData = clientInputList?.filter((item) => item?.Quantity >= 1);
  // const isValidDisable = validData && validData.length > 0;
  // const quantityDisable = qty > 0;

  const validData = useMemo(() => {
    return Array.isArray(clientInputList)
      ? clientInputList?.filter((item) => item?.Quantity >= 1)
      : [];
  }, [clientInputList]);

  const isValidDisable = useMemo(() => {
    return validData.length > 0;
  }, [validData]);

  const quantityDisable = useMemo(() => {
    return qty > 0;
  }, [qty]);

  const placeOrderScipBook = async () => {
    try {
      const response = await axiosInstance.post(scripBook.scripBook, symbol);
      if (!response) {
        return response?.message;
      }
      return response?.data;
    } catch (error) {
      return error;
    }
  };

  const groupListData = useCallback(async () => {
    try {
      const client_ids = group_Clients[apiBody.current?.clients[0]];

      const response = await axiosInstance.post(client.invested_margin, {
        ltp: Number(selectedStockLiveData && selectedStockLiveData?.LTP),
        Percentage: qty,
        client_ids,
      });
      if (!response) {
        return response?.message;
      }
      if (response?.data.data.length) {
        const updatedData = response?.data.data.map((item) => ({
          ...item,
          shares_qty_with_invested:
            item["available_balance"] <= 0 || isNaN(item["available_balance"])
              ? "-"
              : item["shares_qty_with_invested"],
        }));
        setGroupData(updatedData);
      } else {
        setGroupData([]);
      }
      return response?.data.data;
    } catch (error) {
      return error;
    }
  }, [selectedStockLiveData, qty, apiBody, group_Clients]);

  useEffect(() => {
    placeOrderScipBook();
  }, []);

  const handlerGetBrokerMargin = async (symbol) => {
    if (symbol.label) {
      const brokerMargin = {
        brokername: "MOSWAL",
        margin: "4",
        finalmargin: 0
      };
      const message = `No data found for symbol: ${symbol.label} and brokername: MOSWAL`
      try {
        const res =
          await getBrokerMarginHandler(symbol.label, "MOSWAL");
        if (res && Object.keys(res)?.length) {
          if (res?.message) {
            // toast.warn(message)
          }
          setleverageData({ ...brokerMargin, finalmargin: res.finalmargin });
        }
        else {
          setleverageData(brokerMargin);
        }
      } catch (error) {
        console.log("error in get broker margin");
        setleverageData(brokerMargin);
      }
    }
  }



  useEffect(() => {
    setEquityQty();
  }, [switch_GpCl]);

  return (
    <>
      <CustomConfirmationModel
        confirmationToggle={confirmationToggle}
        setConfirmationToggle={setConfirmationToggle}
        orderData={{
          ...apiBody.current,
          orderType: deliveryType,
          productType: product,
          BuySell: buySell ? "B" : "S",
        }}
        submitHandler={placeOrder}
        closeHandler={() => setConfirmationToggle(false)}
        isDisabledSubmit={processRef.current}
      />
      {/* <Confirmation
        confirmationToggle={confirmationToggle}
        setConfirmationToggle={setConfirmationToggle}
        placeOrder={placeOrder}
        closeHandler={closeHandler}
      /> */}
      <nav
        className="navbar-item-z Index-99 h-14 flex items-center justify-between"
        aria-label="Market segment">
        {/* <button
            type="button"
            className={`px-5 py-4 text-base font-bold ${
              !activeTabs
                ? "border-b-2 border-teal-700 text-slate-900"
                : "text-slate-500"
            }`}
            onClick={() => setActiveTabs(!activeTabs)}
          >
            CASH & EQUITY
          </button> */}
        <span className="text-base font-bold text-wealth-800 px-5 py-4">
          <span className='border border-gray-400 px-2 py-1.5 rounded-[5px]'>CASH & EQUITY</span>
        </span>
        <TopRightNavigationButton />
      </nav>

      <div className="flex gap-2 p-2">
        <div className="w-[90%] border border-gray-400 rounded-[8px] bg-white">
          <div className="relative h-[46px] flex items-center gap-10  border-b border-gray-400 px-2">
            <div className="flex">
              <button
                type="button"
                className={`w-[60px] h-[30px] flex items-center justify-center rounded-l-[6px] ${buySell
                  ? "bg-green-200 text-green-600 border-2 border-green-600 font-bold"
                  : "text-gray-500 font-semibold border-2 border-gray-300 bg-gray-300"
                  }`}
                onClick={() => {
                  setBuySell(true);
                  setNavtabs(true);
                  setPlaceOrderVisible(true);
                  apiBody.current = {
                    ...apiBody.current,
                    BuySell: "B",
                  };
                }}
              >
                BUY
              </button>
              <button
                type="button"
                className={`w-[60px] h-[30px] flex items-center justify-center rounded-r-[6px] ${!buySell
                  ? "bg-red-200 text-red-600 border-2 border-red-600 font-bold"
                  : "text-gray-500 font-semibold border-2 border-gray-300 bg-gray-300"
                  }`}
                onClick={() => {
                  setBuySell(false);
                  setNavtabs(false);
                  setPlaceOrderVisible(true);
                  apiBody.current = {
                    ...apiBody.current,
                    BuySell: "S",
                  };
                }}
              >
                SELL
              </button>
            </div>
            <div className="absolute right-1 top-[4px] w-[400px] h-[40px]">
              <CustomSelect
                value={cashSymbol}
                onChange={(symbol) => {
                  setSymbolApi(symbol);
                  handlerGetBrokerMargin(symbol);
                }}
                placeholder="Select Symbol"
                customStyles={customStyles}
                exchangeType={"C"}
              />
            </div>
          </div>
          <div className="w-full p-1">
            {selectedStockLiveData && Object.keys(selectedStockLiveData).length > 0 ? (
              <SymbolCard
                buySell={buySell}
                symbolName={selectedValueSymbol}
                ltp={selectedStockLiveData?.LTP}
                sign={
                  selectedStockLiveData &&
                    selectedStockLiveData?.PrevDayClose &&
                    (
                      selectedStockLiveData?.LTP -
                      selectedStockLiveData?.PrevDayClose
                    )?.toFixed(2) > 0
                    ? "+"
                    : "-"
                }
                percentageChange={
                  selectedStockLiveData?.PrevDayClose &&
                  ((selectedStockLiveData?.LTP -
                    selectedStockLiveData?.PrevDayClose) /
                    selectedStockLiveData?.LTP) *
                  100
                }
                unitChange={
                  selectedStockLiveData?.PrevDayClose &&
                  selectedStockLiveData?.LTP -
                  selectedStockLiveData?.PrevDayClose
                }
                stats={[
                  {
                    label: "VOLUME",
                    value: selectedStockLiveData?.Volume
                      ? numberFormatter(selectedStockLiveData?.Volume)
                      : "-",
                  },
                  { label: "LTQ", value: selectedStockLiveData?.LTQ || "-" },
                  { label: "TIME", value: selectedStockLiveData?.Time || "-" },
                  {
                    label: "LOWERCIRCUIT",
                    value: selectedStockLiveData?.LowerCktLimit ?? "-",
                  },
                  {
                    label: "UPPERCIRCUIT",
                    value: selectedStockLiveData?.UpperCktLimit ?? "-",
                  },
                  {
                    label: "MTF",
                    value: leverageData.margin
                      ? `Upto ${leverageData.margin}x`
                      : "-",
                    emphasis: "success",
                  },
                ]}
              />
            ) : null}
          </div>

        </div>



        <section
          className="last-5 flex bg-white flex-col border border-gray-400 rounded-[8px] w-[55%] h-[200px]"
        >
          <header className="p-2.5">
            <h3
              className={`text-sm font-semibold ${selectedValueSymbol !== "Symbol"
                ? "text-wealth-800"
                : "text-slate-500"
                }`}
            >
              Last Bid/Ask History
            </h3>
          </header>
          <div className="watchlist_theme overflow-hidden p-0">
            <AgGridReact
              ref={gridRefBidAsk}
              onGridReady={(params) => params.api.setRowData([])}
              columnDefs={columns}
              suppressHorizontalScroll={true}
              domLayout="autoHeight"
              overlayNoRowsTemplate="NO DATA FOUND"
            />
          </div>
        </section>
      </div>


      <div className="flex flex-nowrap justify-start gap-2 overflow-x-auto px-2">
        {switch_GpCl == "client" ? (
          <ClientOrder
            apiBody={apiBody}
            clients={clients}
            clientInputList={clientInputList}
            setClientInputList={setClientInputList}
            setCheckValid={setCheckValid}
            checkValid={checkValid}
            buySell={buySell}
            leverageData={leverageData}
            product={product}
          />
        ) : (
          <GroupOrder
            apiBody={apiBody}
            clients={clients}
            groupInputList={groupInputList}
            setGroupInputList={setGroupInputList}
            setCheckValid={setCheckValid}
            checkValid={checkValid}
            buySell={buySell}
            cashEquity={true}
            groupData={groupData}
            setGroupData={setGroupData}
            groupListData={groupListData}
            selectedStockLiveData={selectedStockLiveData}
          />
        )}
        <section
          className={`${classes.orderDetails} ${buySell ? "bg-green-100/60 border-green-400" : "bg-red-100/60 border-red-400"} border   rounded-[8px] bg-white min-w-[280px] flex-[1_1_55%] overflow-hidden overflow-y-hidden  [overflow-wrap:break-word] min-[1366px]:w-full`}
        >
          <div>
            <div className={`border-b px-2 py-1 ${buySell ? "border-green-400" : "border-red-400"} font-bold border-b text-wealth-800 w-full flex items-center`}>
              Orders Details
            </div>

            <div className="items-center py-1 px-1">
              <h3 className="px-2 font-sans text-sm font-medium text-[#2C2C2C]">
                Exchange
              </h3>
              <div className="flex flex-wrap gap-3 pl-1 pr-14 pt-1">
                <label className={`${radioLabelCls}`}>
                  <input
                    type="radio"
                    name="place-exchange"
                    value="NSE"
                    checked={exchange === "NSE"}
                    readOnly
                    disabled
                    className="accent-teal-700"
                  />
                  NSE
                </label>
                <label className={`${radioLabelCls}`}>
                  <input
                    type="radio"
                    name="place-exchange"
                    value="BSE"
                    checked={exchange === "BSE"}
                    readOnly
                    disabled
                    className="accent-teal-700"
                  />
                  BSE
                </label>
              </div>
            </div>

            <div className="mt-1 items-center py-1 px-1">
              <h3 className="px-2 font-sans text-sm font-medium text-[#2C2C2C]">
                Type
              </h3>
              <div className="-mr-1 flex flex-wrap gap-x-2 gap-y-2 pl-1 pt-1">
                <label className={radioLabelCls}>
                  <input
                    type="radio"
                    name="place-delivery-type"
                    value="MKT"
                    checked={deliveryType === "MKT"}
                    onChange={() => {
                      setDeliveryType("MKT");
                      setCheckValid(!checkValid);
                    }}
                    className="accent-teal-700"
                  />
                  Limit With LTP
                </label>
                <label className={radioLabelCls}>
                  <input
                    type="radio"
                    name="place-delivery-type"
                    value="Lim"
                    checked={deliveryType === "Lim"}
                    onChange={() => {
                      setDeliveryType("Lim");
                      setCheckValid(!checkValid);
                    }}
                    className="accent-teal-700"
                  />
                  LIMIT
                </label>
                {/* <label className={radioLabelCls}>
                  <input
                    type="radio"
                    name="place-delivery-type"
                    value="SM"
                    checked={deliveryType === "SM"}
                    onChange={() => {
                      setDeliveryType("SM");
                      setCheckValid(!checkValid);
                    }}
                    className="accent-teal-700"
                  />
                  SLM
                </label> */}
                <label className={radioLabelCls}>
                  <input
                    type="radio"
                    name="place-delivery-type"
                    value="SL"
                    checked={deliveryType === "SL"}
                    onChange={() => {
                      setDeliveryType("SL");
                      setCheckValid(!checkValid);
                    }}
                    className="accent-teal-700"
                  />
                  SLL
                </label>
              </div>
            </div>

            <div className="mt-1 items-center py-1 px-1">
              <h3 className="px-2 pb-1 font-sans text-sm font-medium text-[#2C2C2C]">
                Product
              </h3>
              <div className="flex justify-start gap-2 px-1">
                <label className={radioLabelCls}>
                  <input
                    type="radio"
                    name="place-product"
                    value="NRML"
                    checked={product === "NRML"}
                    onChange={() => setProduct("NRML")}
                    className="accent-teal-700"
                  />
                  DELIVERY
                </label>
                <label className={radioLabelCls}>
                  <input
                    type="radio"
                    name="place-product"
                    value="MIS"
                    checked={product === "MIS"}
                    onChange={() => setProduct("MIS")}
                    className="accent-teal-700"
                  />
                  INTRADAY
                </label>
                <label className={radioLabelCls}>
                  <input
                    type="radio"
                    name="place-product"
                    value="MTF"
                    checked={product === "MTF"}
                    onChange={() => setProduct("MTF")}
                    className="accent-teal-700"
                  />
                  MTF{" "}
                  <span className="primary-text-color"> ( MOSWAL only )</span>
                </label>
              </div>
            </div>

            <div className="mt-18 grid gap-4 px-3">
              <div className="grid gap-3 md:grid-cols-2">
                <div className="space-y-2">
                  <label className="text-sm font-medium text-slate-700">Limit Price</label>
                  <input
                    className="w-full rounded-[8px] border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none transition focus:border-teal-700 focus:ring-1 focus:ring-teal-700/20 disabled:bg-slate-100"
                    placeholder="0.00"
                    type="number"
                    disabled={
                      deliveryType === "MKT" || deliveryType === "SM"
                    }
                    onKeyDown={blockInvalidChar}
                    onChange={({ target: { value } }) => {
                      setInputApi("price", "number", value);
                    }}
                    onBlur={handleChange}
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium text-slate-700">Trigger Price</label>
                  <input
                    className="w-full rounded-[8px] border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none transition focus:border-teal-700 focus:ring-1 focus:ring-teal-700/20 disabled:bg-slate-100"
                    placeholder="0.00"
                    type="number"
                    disabled={
                      deliveryType === "MKT" || deliveryType === "Lim"
                    }
                    onKeyDown={blockInvalidChar}
                    onChange={({ target: { value } }) => {
                      setInputApi("sl_price", "number", value);
                    }}
                    onBlur={handleChange}
                  />
                </div>
              </div>

              {/* <div className="rounded-[8px] border border-slate-300 bg-slate-50 p-4">
                <div className="flex gap-3 sm:flex-row sm:items-center sm:justify-between">
                  <div className="space-y-1">
                    <p className="text-sm font-semibold text-slate-800">Overnight Stop Loss</p>
                    <p className="text-xs text-slate-500">
                      Not available for cash equity orders. This option is shown for awareness only.
                    </p>
                  </div>
                  <div className="flex items-center gap-3 border border-gray-300 rounded-full bg-white px-3 py-2 shadow-sm">
                    <span className="text-sm text-slate-600">Disabled</span>
                    <input
                      type="checkbox"
                      role="switch"
                      aria-checked={isChecked}
                      checked={isChecked}
                      onChange={handleToggle}
                      disabled
                      className="h-5 w-9 rounded-full border border-slate-300 bg-white accent-teal-700"
                    />
                  </div>
                </div>
              </div> */}

              <div className="grid gap-3 sm:grid-cols-2 mb-2">
                <button
                  type="button"
                  className="rounded-[6px] border border-red-600 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
                  onClick={() => {
                    router.push("/equity");
                    closeHandler();
                    setCashSymbol({});
                  }}
                >
                  Cancel
                </button>
                <button
                  type="button"
                  className={`rounded-[6px] px-3 py-2 text-sm font-semibold text-white transition ${placeOrderBtnTone} ${switch_GpCl === "client"
                    ? isValidDisable
                      ? "cursor-pointer"
                      : "cursor-not-allowed"
                    : switch_GpCl === "group"
                      ? quantityDisable
                        ? "cursor-pointer"
                        : "cursor-not-allowed"
                      : "cursor-not-allowed"
                    }`}
                  disabled={
                    switch_GpCl === "client"
                      ? !isValidDisable
                      : switch_GpCl === "group"
                        ? !quantityDisable
                        : true
                  }
                  onClick={() => setConfirmationToggle(true)}
                >
                  Place Order
                </button>
              </div>
            </div>
          </div>
        </section>
      </div>
    </>
  );
};

export default PlaceOrder;

