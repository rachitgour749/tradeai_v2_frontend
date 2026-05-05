import React, { useCallback, useState, useMemo } from "react";
import {
  Text,
  Row,
  Col,
  Grid,
  Spacer,
  Input,
  Button,
  Radio,
  Switch,
} from "@nextui-org/react";
import moment from "moment";
import { useGlobalContext } from "../context/GlobalContext";
import Multiselect from "multiselect-react-dropdown";
import { toast } from "react-toastify";

import Select from "react-select";
import { AgGridReact } from "ag-grid-react";
import OptionChainTable from "../component/options/components/OptionChainTable";
import SymbolSearchOwn from "../component/options/components/SymbolSearchOwn";
import "ag-grid-community/styles/ag-grid.css";
import "ag-grid-community/styles/ag-theme-alpine.css";
import { useRef } from "react";
import { useEffect } from "react";
import SubmitModal from "../component/options/submitModal";
import { useRouter } from "next/router";
import { blockInvalidChar } from "../component/dashboard/watchlist/order/orderComponents/blockInputChars";
import ClientTable from "../component/options/components/clientTable";
import { IconPlus } from "@tabler/icons-react";
import {
  getLTPService,
  getOptionChainData,
  getOptionChainExpiry,
} from "@services/transactions/transactions.service";
import { placeOrder as placeOrder_api } from "@services/transactions/transactions.service";
import SubmitOptionModel from "../component/options/SubmitOptionModel";
import OrderInputGroups from "../component/dashboard/watchlist/order/groups/OrderInputGroups";
import {
  ExchangeNameDerivatives,
  ExchangeShortName,
  indexes,
  liveDataParam,
  warnMessage,
} from "../constant/constant";
import TopRightNavigationButton from "../component/common/TopRightNavigationButton";
import CustomSelect from "../layout/customSelect";
import { formatSymbolWithPrice } from "../component/dashboard/dashboardTables/helpers";
import useFetchOptions from "../component/hooks/useFetchOption";
//mock derivatives response
// var mockOptions = require('../component/options/optionsMock.json');
const customStyles = {
  control: (provided) => ({
    ...provided,
    fontSize: "14px",
  }),
  option: (provided) => ({
    ...provided,
    fontSize: "14px",
  }),
  menu: (provided) => ({
    ...provided,
    zIndex: 9999, // Apply high z-index to the menu
  }),
  menuPortal: (provided) => ({
    ...provided,
    zIndex: 9999,
  }),
};

export default function Options() {
  //const formatter = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR",});
  const [selectedClients, setSelectedClients] = useState([]);
  const [activeTabs, setActiveTabs] = useState(false); //active fno
  const [qty, setQty] = useState(0);
  const [optDropdown, setOptDropdown] = useState([]);
  const [submitVisible, setSubmitVisible] = useState(false);
  const [deliveryType, setDeliveryType] = useState("MKT");
  const [lotSize, setLotSize] = useState(0);
  const [Ltp, setLtp] = useState(0);
  const [isSelectedSymbolFlagData, setIsSelectedSymbolFlagData] = useState({});
  const atmScriptCode = useRef();
  const [clientTableData, setClientTableData] = useState([]);
  const isLastBid = useRef(false);
  const selectedScriptCode = useRef();
  const selectedOption = useRef(null);
  const selectedSymbolVal = useRef(null);
  const [selectedStrikeVal, setSelectedStrikeVal] = useState(null);
  const [selectedExpiryVal, setSelectedExpiryVal] = useState(null);
  const [isSubscribe, setIsSubscribe] = useState(false);
  const [isSubscribeLTP, setIsSubscribeLTP] = useState(false);

  const [selectedSymbol, setSelectedSymbol] = useState([]);
  const [exchange, setExchange] = useState("NSE");
  const [modelOption, setModelOption] = useState(false);
  const filters = useRef({
    symbol: "",
    strike: "",
    expiry: "",
  });
  const router = useRouter();
  const selectedSharePrice = useRef();
  const [atmPrice, setATMPrice] = useState();
  const [product, setProduct] = useState("NRML");
  const [currentData, setCurrentData] = useState();
  const [LTPDataValue, setLTPDataValue] = useState("");
  const [SelectFOItem, setSelectFOItem] = useState([]);
  const [BuyData, setBuyData] = useState("");
  const showCurrentOptions = useRef([]);
  const showPreviousOptions = useRef([]);
  const gridRef = useRef();
  const gridRefLastBid = useRef();
  const isFuture = useRef(false);
  const addClientRef = useRef(false);
  const [GroupData, setGroupData] = useState("client");
  const [isSubmitButtonDisabled, setIsSubmitButtonDisabled] = useState({
    cellValueClicked: true,
    addClients: true,
    addGroups: true,
  });
  const [gridRowdata, setGridRowdata] = useState([]);
  const [futureExpiry, setFutureExpiry] = useState({});
  const [allSymbolData, setAllSymbolData] = useState({});
  const [watchlistSymbolFlag, setWatchlistSymbolFlag] = useState(false);
  var columns = [
    { headerName: "S.No.", field: "sno", width: 100, hide: true }, // Adjust column width as needed
    { headerName: "Bid QTY", field: "BidQty", width: 100 }, // Adjust column width as needed
    { headerName: "Bid Rate", field: "BidRate", width: 100 }, // Adjust column width as needed
    { headerName: "Ask QTY", field: "OfferQty", width: 100 }, // Adjust column width as needed
    { headerName: "Ask Rate", field: "OfferRate", width: 100 }, // Adjust column width as needed
  ];
  const {
    clients,
    getClientsIds,
    ExpiryDropdown, //expiry dropdown
    optionSymbolsDropdown, //indexes dropdown
    optionIndexesDropdown, //select symbol dropdown
    setPlaceOrderVisible,
    liveDataProcess,
    liveDataProcessIIFLSMC,
    currentSocketBroker,
    setLTPData,
    group_Clients,
    setSelectedGroup,
    selectedGroup,
    addClientsOptions,
    apiBody,
    groupInputList,
    setGroupInputList,
    shares,
    clientsData,
    registerSymbolForLiveData,
    liveData,
    recordsLimit,
  } = useGlobalContext();

  const { state } = router?.query;

  const exchangeType = "D";
  const { optionData, setOptionData, fetchOptions } = useFetchOptions(
    exchangeType,
    false
    // state ? false : false
  );

  useEffect(() => {
    if (state) {
      setBuyData(state === "true" ? "Buy" : state === "false" ? "Sell" : "");
      const stockName = apiBody?.current?.SelectValue?.symbolName;
      console.log("apiBody?.current", apiBody?.current);
      fetchOptions(stockName);
      // setWatchlistSymbolFlag(true);
    }
  }, [state]);

  // useEffect(() => {
  //   console.log("optionData", optionData);
  //   if (state && watchlistSymbolFlag) {
  //     const stockName = apiBody?.current?.SelectValue?.symbolName;
  //     console.log("watchlistSymbolFlag", watchlistSymbolFlag, stockName);
  //     setOptionData((prev) =>
  //       prev.length > 1 ? prev.filter((item) => item.label === stockName) : prev
  //     );
  //     setWatchlistSymbolFlag(false);
  //   }
  // }, [state, watchlistSymbolFlag]);

  useEffect(() => {
    clientTableData.forEach(({ ClientId }) => {
      if (clients.current.data[ClientId]) {
        clients.current.data[ClientId].Quantity = 1;
      }
    });
  }, [clientTableData]);

  useEffect(() => {
    if (optionData?.length) {
      const updatedOption =
        optionData?.length > 1
          ? optionData.filter(
            (item) =>
              +item.Scripcode === +apiBody?.current?.SelectValue?.scripCode
          )
          : optionData;
      if (Array.isArray(updatedOption) && updatedOption[0]) {
        setSelectedSymbol([updatedOption[0]]);
        handleSymbolSelect(updatedOption[0]);
      }
      // setSelectedSymbol([optionData[0]]);
      // handleSymbolSelect(optionData[0]);
    }
  }, [optionData]);

  const handleQTY = (event) => {
    setQty(event.target.value);
  };
  const apiBodyDervatives = useRef({
    BuySell: "BUY",
    sym: null,
    disclose_qty: null,
    price: 0,
    intraday: false,
    sl_price: 0,
    exch: null,
    LotSize: 1,
    Scripcode: null,
    exch_id: null,
    clients: [],
  });

  useEffect(() => {
    setIsSubmitButtonDisabled((prev) => ({
      ...prev,
      addClients: clientTableData.length ? false : true,
      addGroups: groupInputList.length ? false : true,
    }));
  }, [clientTableData, groupInputList]);

  const handleGroupData = (data) => {
    setGroupData(data);
  };

  const addClientsHandler = async () => {
    let addClients1 = apiBodyDervatives.current.clients;
    if (addClientRef.current || !addClients1.length) return;
    addClientRef.current = true;

    await getClientsIds();
    let tempClients = [];
    addClients1.forEach((client, index) => {
      let clientData = clients.current["data"][client];

      const ltp = +currentData?.ltp;
      const lotSize = +currentData?.lotSize;
      const isSell = currentData?.orderSide === "Sell";

      const requiredMargin =
        !currentData ||
          !Object.keys(currentData).length ||
          Ltp === undefined ||
          !ltp ||
          +clientData.Quantity <= 0 ||
          isSell
          ? "-"
          : ltp * +clientData.Quantity * lotSize;

      tempClients.push({
        ...clientData,
        requiredMargin,
      });
    });

    setClientTableData((prev) => [...prev, ...tempClients]);
    apiBodyDervatives.current.clients = [];
    setSelectedClients([]);
    addClientRef.current = false;
  };

  //variable to store the clicked column
  const findRowIndexWithValue = (rowData) => {
    const closest =
      rowData.length !== 0 &&
      rowData.reduce((a, b) => {
        return Math.abs(b.strikes - selectedSharePrice.current) <
          Math.abs(a.strikes - selectedSharePrice.current)
          ? b
          : a;
      });

    setATMPrice(closest.strikes);
    const rowIndex =
      rowData &&
      rowData.findIndex(
        (row) => row && row.call_Scripcode === closest.call_Scripcode
      );
    return rowIndex;
  };
  // Function to scroll to the row with value 6
  const scrollToRowWithValue = () => {
    setTimeout(() => {
      if (gridRef.current) {
        const rowData = [];
        gridRef?.current?.api?.forEachNode(({ data }) => rowData.push(data));
        if (rowData.length !== 0) {
          const rowIndex = findRowIndexWithValue(rowData);
          if (rowIndex !== -1 && gridRef.current) {
            gridRef.current.api.ensureIndexVisible(rowIndex - 5, "top");
          }
        }
        const rowCount = gridRef.current.api.getDisplayedRowCount();
        const middleRowIndex = Math.floor(rowCount / 2); // Find the middle row
        gridRef.current.api.ensureIndexVisible(middleRowIndex, "middle"); // Scroll to middle row
      }
    }, 500);
  };

  //To fill up the option chain grid
  const handleLiveData = (msg) => {
    if (msg.type === "LIVE_DATA") {
      const tickdata = msg.data;

      let symbolInfo = showCurrentOptions.current.find(
        (sym) => sym.Scripcode === tickdata.ScripCode
      );
      if (symbolInfo) {
        let rowNode = gridRef?.current?.api?.getRowNode(symbolInfo.StrikeRate);
        if (rowNode) {
          if (tickdata.Type === "LTP" && msg.broker === "MOSWAL") {
            if (symbolInfo.CPType === "CE") {
              rowNode.setDataValue("call_oi", tickdata.LTP_Open_Interest);
              rowNode.setDataValue("call_ltp", tickdata.LTP_Rate);
            }
            if (symbolInfo.CPType === "PE") {
              rowNode.setDataValue("put_oi", tickdata.LTP_Open_Interest);
              rowNode.setDataValue("put_ltp", tickdata.LTP_Rate);
            }
          } else if (msg.broker === "IIFL") {
            if (symbolInfo.CPType === "CE") {
              if (tickdata.Type === "OpenInterest")
                rowNode.setDataValue("call_oi", tickdata.OpenInterest);
              if (tickdata.Type === "MarketDepth")
                rowNode.setDataValue("call_ltp", tickdata.LTP);
            }
            if (symbolInfo.CPType === "PE") {
              if (tickdata.Type === "OpenInterest")
                rowNode.setDataValue("put_oi", tickdata.OpenInterest);
              if (tickdata.Type === "MarketDepth")
                rowNode.setDataValue("put_ltp", tickdata.LTP);
            }
          }
        }
      }
    }
  };

  const handleLiveLTP = useCallback(
    (msg) => {
      if (msg.type === "LTP") {
        const data = msg?.data || {};

        if (isSubscribeLTP) return;

        setIsSubscribeLTP(true);
        const symbolLabel = selectedSymbol[0]?.label;
        const price = symbolLabel ? data[symbolLabel]?.Price : null;
        if (data) setAllSymbolData(data);

        if (price) {
          setCurrentData((prev) => {
            const updatedData = {
              ...prev,
              ltp: price,
            };
            return updatedData;
          });
        } else {
          console.error("Price not found for symbol:", symbolLabel);
        }
      }
    },
    [isSubscribeLTP]
  );

  const selectedSymbolDatahandler = (currentOption) => {
    let symbolInfo = currentOption;

    gridRefLastBid?.current?.api.setRowData([]);
    if (symbolInfo) {
      setLotSize(symbolInfo?.LotSize); // lot size of selected option

      const selectedOptionData = {
        scripCode: symbolInfo?.Scripcode,
        symbol: symbolInfo?.label,
        strikeRate: symbolInfo?.StrikeRate,
        cpType: symbolInfo?.CPType,
        orderSide: "",
        ltp: 0,
        lotSize: symbolInfo?.LotSize,
      };
      setCurrentData(selectedOptionData);
      setLTPDataValue(symbolInfo?.CPType === "CE" ? "Call_LTP" : "PUT_LTP");
      registerSymbolForLiveData("register", [currentOption], true);

      apiBodyDervatives.current = {
        ...apiBodyDervatives.current,
        sym: symbolInfo?.label,
        LotSize: symbolInfo?.LotSize,
        Scripcode: symbolInfo?.Scripcode,
        exch:
          symbolInfo?.Exch === "NSE"
            ? "NSEFO"
            : symbolInfo?.Exch === "BSE"
              ? "BSEFO"
              : "MCXFO",
      };

      //to make it sumbit button true if option selected
      setIsSubmitButtonDisabled((prev) => ({
        ...prev,
        cellValueClicked: false,
      }));
    }
  };

  useEffect(() => {
    if (!Object.keys(isSelectedSymbolFlagData).length) return;

    selectedSymbolDatahandler(isSelectedSymbolFlagData);
  }, [isSelectedSymbolFlagData]);

  useEffect(() => {
    if (!Object.keys(isSelectedSymbolFlagData).length) return;

    setCurrentData((prev) => ({
      ...prev,
      orderSide: BuyData === "Buy" ? "BUY" : "SELL",
    }));
  }, [isSelectedSymbolFlagData, BuyData]);

  //To show last bid ask for selected product
  useEffect(() => {
    const sc = String(currentData?.scripCode);
    if (liveData[sc]) {
      const bidAsk = liveData[sc].BidAsk;
      gridRefLastBid?.current?.api.setRowData(bidAsk);
    }
  }, [liveData[String(currentData?.scripCode)]?.BidAsk, currentData?.scripCode]);

  const clientsOptionsData = useMemo(() => {
    if (!clientsData.length) return [];
    const alreadyAddedclients =
      clientTableData.map((item) => item.ClientId) || [];
    return (
      alreadyAddedclients
        ? clientsData.filter(
          (item) => !alreadyAddedclients.includes(item.clientId)
        )
        : clientsData
    ).map((client) => ({
      value: client.clientId, // Save clientId as the value
      label: `${client.clientName
        ? `${client.clientId} (${client.clientName})`
        : `${client.clientId}`
        }`, // Display clientId (clientName)
    }));
  }, [clientsData, clientTableData]);

  useEffect(() => {
    getClientsIds();
    setOptDropdown([{ label: "Select Symbol", value: "Select Symbol" }]);

    if (currentSocketBroker === "MOSWAL") {
      liveDataProcess.on("message", (msg) => {
        handleLiveData(msg);
      });
    } else if (currentSocketBroker === "IIFL" || currentSocketBroker === "SMC")
      liveDataProcessIIFLSMC.on("message", (msg) => {
        handleLiveData(msg);
      });
  }, [
    currentSocketBroker,
    selectedSymbolVal.current,
    selectedOption.current,
    selectedSymbol,
  ]);

  // useEffect(() => {
  //   if (!Object.keys(isSelectedSymbolFlagData).length) return;

  //   if (currentSocketBroker === "MOSWAL") {
  //     liveDataProcess.on("message", (msg) => {
  //       console.log("symbol2 is updated");
  //       handleLiveLTP(msg);
  //     });
  //   } else if (currentSocketBroker === "IIFL" || currentSocketBroker === "SMC")
  //     liveDataProcessIIFLSMC.on("message", (msg) => {
  //       handleLiveLTP(msg);
  //     });
  // }, [isSubscribeLTP, isSelectedSymbolFlagData]);

  useEffect(() => {
    if (!Object.keys(isSelectedSymbolFlagData).length) return;

    const handleMessage = (msg) => {
      handleLiveLTP(msg);
    };

    if (currentSocketBroker === "MOSWAL") {
      liveDataProcess.on("message", handleMessage);
    } else if (
      currentSocketBroker === "IIFL" ||
      currentSocketBroker === "SMC"
    ) {
      liveDataProcessIIFLSMC.on("message", handleMessage);
    }

    return () => {
      liveDataProcess?.off("message", handleMessage);
      liveDataProcessIIFLSMC?.off("message", handleMessage);
    };
  }, [isSubscribeLTP, isSelectedSymbolFlagData, currentSocketBroker]);

  useEffect(() => {
    if (!Object.keys(isSelectedSymbolFlagData).length) return;

    const symbolLabel = selectedSymbol[0]?.label;
    const price =
      symbolLabel && allSymbolData ? allSymbolData?.[symbolLabel]?.Price : null;

    if (price) {
      setCurrentData((prev) => {
        const updatedData = {
          ...prev,
          ltp: prev?.ltp || price,
        };
        return updatedData;
      });
    } else {
      console.error("Price not found for symbol:", symbolLabel);
    }
  }, [allSymbolData, isSelectedSymbolFlagData]);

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

    (GroupData === "group" ? groupInputList : clientTableData).map((cl) => {
      newApiBody[cl.ClientId] = {
        OrderSide: BuyData === "Buy" ? "BUY" : "SELL",
        Symbol: currentData?.symbol,
        LimitPrice: oldApiBody.price,
        SLTriggerPrice: oldApiBody.sl_price,
        Exchange: oldApiBody.exch,
        LotSize: oldApiBody.LotSize,
        Scripcode: currentData?.scripCode,
        Quantity: +cl.Quantity,
        ProductType: product,
        OrderType: orderType(),
        OverNightSL: isChecked ? "ON" : "OFF",
      };
    });
    return newApiBody;
  };

  //setting input for apibody
  const setInputApi = (field, type, value) => {
    if (type == "number") {
      apiBodyDervatives.current[field] = Number(value);
    } else if (type == "string") {
      apiBodyDervatives.current[field] = String(value);
    } else if (type == "float") {
      apiBodyDervatives.current[field] = float(value);
    } else if (type == "boolean") {
      apiBodyDervatives.current[field] = value;
    }
    // setCheckValid(!checkValid);
  };

  const handleModelOpen = () => {
    setModelOption(true);
  };
  const processRef = useRef(false);
  const handleSubmit = async () => {
    if (processRef.current) return;
    processRef.current = true;
    const reqBody = convertApiBody(apiBodyDervatives.current);

    const filteredrequiredApiBody = Object.fromEntries(
      Object.entries(reqBody).filter(([key, value]) => value.Quantity !== 0)
    );

    const result = await placeOrder_api(filteredrequiredApiBody, "apiToken");
    setIsSubmitButtonDisabled({
      cellValueClicked: true,
      addClients: true,
      addGroups: true,
    });
    setTimeout(() => {
      processRef.current = false;
    }, 1000);
    if (result) toast.success(warnMessage.success_order_message);
    setModelOption(false);
    router.push("/equity");
  };

  //setting apibody on selected options
  const handleSymbolSelect = async (symbol) => {
    gridRefLastBid?.current?.api.setRowData([]);
    gridRef?.current?.api.setRowData([]);
    setLotSize(symbol.LotSize);

    if (selectedSymbol.length)
      registerSymbolForLiveData("unregister", selectedSymbol, true);

    const selectedOptionData = {
      exchange: symbol.Exch,
      scripCode: String(symbol?.Scripcode),
      symbol: symbol?.label,
      strikeRate: symbol?.StrikeRate,
      cpType: symbol?.CPType,
      ltp: 0,
      lotSize: symbol?.LotSize,
    };
    setCurrentData(selectedOptionData);

    apiBodyDervatives.current = {
      ...apiBodyDervatives.current,
      sym: symbol.label,
      LotSize: symbol.LotSize,
      Scripcode: symbol.Scripcode,
      exch:
        symbol.Exch === "NSE"
          ? "NSEFO"
          : symbol.Exch === "BSE"
            ? "BSEFO"
            : "MCXFO",
    };

    setIsSelectedSymbolFlagData(symbol);
    setLtp(symbol.ltp || 0);
    setSelectedSymbol([symbol]);
    setExchange(symbol.Exch);
    setIsSubscribe((prev) => !prev);
    const symbolValue = symbol.label.split(" ")[0];
    if (symbol) atmScriptCode.current = symbol.Scripcode;
    // const symbolValue = symbol.value.split(" ")[0];
    const valueInIndex = optionIndexesDropdown?.current?.find(
      (idx) => idx.value === symbolValue
    );

    // const valueInOptions = optionSymbolsDropdown.current?.find(
    //   (idx) => idx.value === symbolValue
    // );

    const valueInOptions = {
      label: symbolValue,
      value: symbolValue,
    };

    const symbolFound = valueInIndex || valueInOptions;
    // if (valueInIndex) {
    //   selectedOption.current = valueInIndex;
    // } else {
    //   selectedSymbol = valueInOptions;
    // }

    if (valueInIndex) {
      // selectedSymbol = valueInOptions;
    } else {
      selectedOption.current = valueInIndex;
    }

    //for auto dropdown selection of symbol/index/expiry
    if (symbolFound) {
      const expiry = symbol.label.split(" ");
      // const expiry = symbol.value.split(" ");

      if (expiry.length > 4) {
        isFuture.current = false;
        const expirydataLtp =
          (await handleFilter(
            symbolFound,
            valueInIndex ? "option" : "symbol",
            symbol.Exch
          )) || "";

        let date = expiry[1];
        let month = expiry[2];
        let year = expiry[3];
        const formattedExpiry = `${date}-${month}-${year}`;

        const findExpiry = {
          label: formattedExpiry,
          value: formattedExpiry,
        };

        if (findExpiry && expirydataLtp) {
          await handleFilter(findExpiry, "expiry", symbol.Exch, expirydataLtp);
        }
      } else {
        // handleFilter(symbolFound, valueInIndex ? "option" : "symbol", symbol.Exch);
        isFuture.current = true;
      }

      // let prev = showPreviousOptions?.current;
      // registerSymbolForLiveData("unregister", prev, true);
      // registerSymbolForLiveData("register", [registerData], true);

      selectedScriptCode.current = symbol.Scripcode;
      isLastBid.current = true;
      gridRef?.current?.api.setRowData([]);
    }
  };

  useEffect(() => {
    if (selectedSymbol.length) {
      setIsSubscribeLTP(false);
      registerSymbolForLiveData("register", selectedSymbol, true);
    }
  }, [selectedSymbol, isSubscribe]);

  const handleAtm = useCallback(
    async (scripcode, symbol, exchange) => {
      if (shares && shares?.[symbol]) {
        let ltp = shares?.[symbol]?.Price;
        setLtp(ltp || 0);
        selectedSharePrice.current = ltp;
        scrollToRowWithValue();
        return ltp;
      } else {
        let ltp = await getLTPService({
          scripcodes: [{ [exchange]: scripcode }],
        });
        if (ltp && ltp.length !== 0) {
          setLtp(ltp[0]?.ltp || 0);
          selectedSharePrice.current = ltp[0]?.ltp;
          scrollToRowWithValue();
        }
        return ltp[0]?.ltp;
      }
    },
    [atmScriptCode.current]
  );

  console.log("ExpiryDropdown", ExpiryDropdown.current)

  //changing options on strike price
  const handleFilter = async (
    { value },
    type,
    exch = "",
    expirydataLtp = ""
  ) => {
    isLastBid.current = false;
    isFuture.current = false;
    let currentStrikeRate_OptionsList = [];
    // setFilters({ ...filters, type: value });
    // filters.current = {...filters.current,[type]:value}
    gridRef?.current?.api?.setRowData([]);
    gridRefLastBid?.current?.api?.setRowData([]);
    switch (type) {
      case "option":
      case "symbol":
        filters.current = { symbol: value, strike: "", expiry: "" };
        if (type === "option") {
          selectedOption.current = { label: value, value };
          selectedSymbolVal.current = null;
        } else {
          selectedSymbolVal.current = { label: value, value };
          selectedOption.current = null;
        }
        setSelectedExpiryVal(null);
        setSelectedStrikeVal(null);
        setCurrentData({});
        setIsSubmitButtonDisabled((prev) => ({
          ...prev,
          cellValueClicked: true,
        }));
        let selectedExchange =
          exch === "MCX" ? "M" : exch === "BSE" ? "B" : "N";
        let optionExpiryList = await getOptionChainExpiry({
          exch: selectedExchange,
          exch_type: "D",
          full_name: value,
          cp_type: "CE",
        });
        if (exch) setExchange(exch);
        if (optionExpiryList) {
          let expiries = await optionExpiryList?.data.map((item) => {
            return {
              label: `${item.Expiry}(${item.Exch})`,
              value: `${item.Expiry}`,
            };
          });
          ExpiryDropdown.current = expiries;
        }
        let futureExpiryList = await getOptionChainExpiry({
          exch: selectedExchange,
          exch_type: "D",
          full_name: value,
          cp_type: "XX",
        });
        if (futureExpiryList) {
          setFutureExpiry(futureExpiryList.data[0]); //coming future expiry for the selected symbol
          return futureExpiryList.data[0];
        }
        break;
      case "expiry":
        filters.current = { ...filters.current, expiry: value, strike: "" };
        let ltpRecord = null;
        const stockExchange =
          ExchangeNameDerivatives[
          expirydataLtp ? expirydataLtp.Exch : futureExpiry?.Exch
          ] || "MCX";
        let scripCode = expirydataLtp
          ? expirydataLtp.Scripcode
          : futureExpiry?.Scripcode;

        if (!selectedOption.current) {
          let symbol =
            selectedSymbolVal.current?.value || filters.current?.symbol;
          //  let updateExchange =
          //     futureExpiry?.Exch === "NSE"
          //       ? "NSEFO"
          //       : futureExpiry?.Exch === "BSE"
          //       ? "BSEFO"
          //       : "MCX";

          setExchange(expirydataLtp ? expirydataLtp.Exch : futureExpiry?.Exch);
          ltpRecord = await handleAtm(scripCode, symbol, stockExchange);
          setLotSize(
            expirydataLtp ? expirydataLtp.LotSize : futureExpiry?.LotSize
          );
        } else {
          let symbolName =
            selectedSymbolVal.current?.value || filters.current?.symbol;
          ltpRecord = await handleAtm(
            scripCode,
            // atmScriptCode.current,
            symbolName,
            stockExchange
          );
        }

        if (ltpRecord) {
          let param = {
            name: selectedSymbolVal.current?.value || filters.current?.symbol,
            strikeRate: ltpRecord,
            expiry: Number(moment(value)?.format("YYYYMMDD")),
            exch: ExchangeShortName[stockExchange || exchange],
            exchType: "D",
            recordsLimit: recordsLimit,
            // recordsLimit: 60,
          };

          setGridRowdata([]);
          let fnOOptionChain = await getOptionChainData(param);
          let gridData = [];

          for (const item of fnOOptionChain) {
            //To insert only unique strike rate in grid
            const isStrikeRateExists = gridData.some(
              (strike) => strike.strikes === item.StrikeRate
            );

            if (!isStrikeRateExists) {
              gridData.push({
                id: item.StrikeRate,
                call_ltp: 0,
                call_oi: 0,
                strikes: item.StrikeRate,
                put_ltp: 0,
                put_oi: 0,
              });
            }
          }

          setGridRowdata(gridData);
          currentStrikeRate_OptionsList = fnOOptionChain;
          setSelectedExpiryVal({
            label: `${value} (${futureExpiry?.Exch || exchange})`,
            value: value,
          });
          setSelectedStrikeVal(null);
        }
        break;
    }
    let prev = showPreviousOptions?.current;
    showPreviousOptions.current = currentStrikeRate_OptionsList;
    if (
      currentStrikeRate_OptionsList &&
      (filters.current.symbol !== "" || filters.current.option !== "") &&
      filters.current.expiry !== ""
    ) {
      // let tempCurrentOptions = showCurrentOptions.current;

      showCurrentOptions.current = currentStrikeRate_OptionsList; //assingning new selected options
      // showPreviousOptions.current = tempCurrentOptions;
      //setExchange(currentStrikeRate_OptionsList[0]?.Exch);
      setOptDropdown(currentStrikeRate_OptionsList);

      // let prev = showPreviousOptions?.current;
      registerSymbolForLiveData("unregister", prev, true);
      registerSymbolForLiveData(
        "register",
        currentStrikeRate_OptionsList,
        true
      );
    }
  };

  const rowClassRules = useMemo(() => {
    return {
      // row style function
      "highlight-row": (params) => {
        return params.data.strikes === atmPrice;
      },
    };
  }, [atmPrice]);

  const getLtp = async (symbol, prev) => {
    if (symbol?.Scripcode) {
      let data = [
        {
          value: symbol.value,
          Scripcode: symbol.Scripcode,
          Exch: exchange,
          ExchType: "CASH",
        },
      ];
      registerSymbolForLiveData("register", data, true);
      registerSymbolForLiveData("unregister", prev, true);
    }
  };

  useEffect(() => {
    return () => {
      setPlaceOrderVisible(activeTabs);
    };
  }, []);

  const [isChecked, setChecked] = useState(false);

  const handleToggle = () => {
    setChecked(!isChecked);
  };

  const onCellValueChanged = (
    currentLtp,
    orderSide,
    boolean,
    optionSide,
    data,
    strikes
  ) => {
    let symbolInfo = showCurrentOptions.current.find(
      (sym) =>
        sym.StrikeRate === strikes &&
        sym.CPType === (optionSide === "PUT_LTP" ? "PE" : "CE")
    );
    gridRefLastBid?.current?.api.setRowData([]);
    if (symbolInfo) {
      setSelectedSymbol(symbolInfo?.label); //selected option symbol
      setLotSize(symbolInfo?.LotSize); // lot size of selected option
      setLTPData(currentLtp);
      setIsSelectedSymbolFlagData({});

      const selectedOptionData = {
        scripCode: symbolInfo?.Scripcode,
        symbol: symbolInfo?.label,
        strikeRate: symbolInfo?.StrikeRate,
        cpType: symbolInfo?.CPType,
        orderSide: orderSide,
        ltp: symbolInfo.CPType === "CE" ? data.call_ltp : data.put_ltp,
        lotSize: symbolInfo?.LotSize,
      };
      setCurrentData(selectedOptionData);
      setBuyData(orderSide);
      setLTPDataValue(optionSide);
      //setSelectFOItem(data);
      //setOptDropdown(symbolInfo);

      apiBodyDervatives.current = {
        ...apiBodyDervatives.current,
        sym: symbolInfo?.label,
        LotSize: symbolInfo?.LotSize,
        Scripcode: symbolInfo?.Scripcode,
        exch:
          symbolInfo?.Exch === "NSE"
            ? "NSEFO"
            : symbolInfo?.Exch === "BSE"
              ? "BSEFO"
              : "MCXFO",
      };

      //to make it sumbit button true if option selected
      setIsSubmitButtonDisabled((prev) => ({
        ...prev,
        cellValueClicked: false,
      }));
    }
  };

  // const modifiedData = {
  //   ...SelectFOItem,
  //   label:
  //     LTPDataValue === "Call_LTP"
  //       ? SelectFOItem.call_label
  //       : SelectFOItem.put_label,
  // };
  // delete modifiedData.call_label;

  // let SelectbasketData = [];
  // SelectbasketData.push(modifiedData);

  const toastText = useMemo(() => {
    if (isSubmitButtonDisabled.cellValueClicked) {
      return `Please select the stocks to continue.`;
    }
    const isSelectedClients =
      GroupData === "group"
        ? isSubmitButtonDisabled.addGroups
        : isSubmitButtonDisabled.addClients;

    if (isSelectedClients) {
      return `Please select the clients to continue.`;
    }
    return ``;
  }, [isSubmitButtonDisabled, GroupData]);

  const handleToaster = () => {
    if (toastText) toast.error(toastText);
  };

  const gridOptions = {
    getRowId: (params) => params.data.strikes, // Define how to get the unique row ID
  };

  useEffect(() => {
    return () => {
      setSelectedGroup(new Set(["Groups"]));
      setGroupInputList([]);
    };
  }, []);

  return (
    <>
      <SubmitModal
        submitVisible={submitVisible}
        setSubmitVisible={setSubmitVisible}
      />
      <div className="h-[50px] items-center flex px-2 justify-between">
        <div activeColor="primary" hideIn="xs" variant="underline">
          <div
            isActive={!activeTabs}
            className="border border-gray-400 rounded-[6px] px-2 py-1 text-[15px] font-bold text-wealth-800"
            onClick={() => {
              // closeHandler();
              router.push("/options");
              setActiveTabs(!activeTabs);
            }}
          >
            FUTURE & OPTION
          </div>
        </div>
        <TopRightNavigationButton />
      </div>
      <div className="h-[calc(100vh-140px)]">
        <div className='flex w-full'>
          <div className="flex flex-col w-[90%] p-2">
            <div className='flex justify-between gap-3 border border-gray-400 px-2 py-1 rounded-[6px] bg-white'>
              <div className="w-full">
                <div className="py-[2px]">
                  <span className="text-[14px] font-semibold text-slate-700">Select Symbol</span>
                </div>
                <div className="">
                  <CustomSelect
                    placeholder="Search Symbol"
                    onChange={async (selectedVal) => {
                      if (selectedVal) {
                        handleSymbolSelect(selectedVal);
                      }
                    }}
                    value={selectedSymbol}
                    exchangeType={"D"}
                  />
                </div>
                {/* <Row>
                      <Text css={{ fontWeight: "bold", fontFamily: "$sans" }}>
                        {" "}
                        LTP : {(Ltp && Ltp?.toFixed(2)) || "-"}
                      </Text>
                    </Row> */}
              </div>

              <div className="w-full">
                <div className="flex gap-1 py-1">
                  <button
                    className={`${GroupData === "client" ? "bg-wealth-500 text-white font-semibold" : ` text-gray-700`
                      } rounded-[5px] flex items-center justify-center px-1.5 py-[1px] text-[13px]`}
                    onClick={() => handleGroupData("client")}
                  >
                    Clients
                  </button>

                  <button
                    className={`${GroupData === "group" ? `primary-button font-semibold` : ``
                      } rounded-[5px] flex items-center justify-center px-1.5 py-[1px] text-[13px]`}
                    href="#"
                    onClick={() => handleGroupData("group")}
                  >
                    Groups
                  </button>
                </div>
                {GroupData === "client" ? (
                  <div className="clients-choose w-full flex items-start gap-2">
                    <div className="flex-1">
                      <Multiselect
                        className="optionsClients"
                        isObject={true}
                        // label={""}
                        onKeyPressFn={function noRefCheck() { }}
                        onRemove={(item) => {
                          const selectedValuesIds = item.map(
                            (item) => item.value
                          );
                          apiBodyDervatives.current = {
                            ...apiBodyDervatives.current,
                            clients: selectedValuesIds,
                          };
                          setSelectedClients(item);
                        }}
                        style={{
                          searchBox: {
                            minHeight: "32px",
                            padding: "0 10px",
                            display: "flex",
                            alignItems: "center",
                            flexWrap: "wrap",
                            fontSize: "14px",
                            borderColor: "#cccccc",
                            borderRadius: "4px",
                          },
                        }}
                        onSearch={function noRefCheck() { }}
                        selectedValues={selectedClients}
                        onSelect={(item) => {
                          const selectedValuesIds = item.map(
                            (item) => item.value
                          );
                          apiBodyDervatives.current = {
                            ...apiBodyDervatives.current,
                            clients: selectedValuesIds,
                          };
                          setSelectedClients(item);
                        }}
                        //replace this with list of available symbols api
                        // options={filteredOptions}
                        options={clientsOptionsData}
                        placeholder="Select Clients"
                        maxSelectedValues={3}
                        displayValue="label"
                        selectedValueDecorator={(selected, _options) => {
                          return _options?.value;
                        }}
                      ></Multiselect>
                    </div>

                    <button
                      className="bg-wealth-800 rounded-[5px] h-[32px] w-[32px] text-white flex justify-center items-center font-bold text-[16px] shrink-0"
                      onClick={addClientsHandler}
                    >+</button>
                  </div>
                ) : (
                  <div className='flex items-center gap-2'>
                    <Multiselect
                      className="groupDropDown-fno"
                      isObject={false}
                      onKeyPressFn={function noRefCheck() { }}
                      onRemove={function noRefCheck() { }}
                      onSearch={function noRefCheck() { }}
                      selectedValues={selectedGroup}
                      singleSelect={true}
                      onSelect={(item) => {
                        setSelectedGroup(item);
                      }}
                      options={Object?.keys(group_Clients)}
                      placeholder="Select Group"
                    ></Multiselect>

                    <input
                      className="border border-green-800 h-[32px] w-full px-1 rounded-[5px] text-sm"
                      placeholder="No. of Lots"
                      onChange={(event) => {
                        apiBody.current = {
                          ...apiBody.current,
                          qty: Number(event.target.value),
                        };
                        setQty(apiBody.current.qty);
                      }}
                    />
                    <button
                      className={`${qty <= 0 ? `` : "bg-wealth-800 text-white"
                        } rounded-[5px] bg-gray-300 text-gray-700 h-[32px] px-3 mr-1 text-sm text-[14px]`}
                      disabled={qty <= 0}
                      onClick={() => {
                        addClientsOptions();
                      }}
                    >
                      Add
                    </button>
                  </div>
                )}
              </div>
            </div>
            {GroupData === "client" ? (
              <div className="w-full flex mt-2 bg-white">
                <ClientTable
                  lotSize={lotSize}
                  clientTableData={clientTableData}
                  Ltp={Ltp}
                  currentData={currentData}
                  setClientTableData={setClientTableData}
                  LTPPrice={(Ltp && Number(Ltp)?.toFixed(2)) || 0}
                />
              </div>
            ) : (
              <OrderInputGroups
                lotSize={lotSize}
                Ltp={Ltp}
                currentData={currentData}
                groupInputList={groupInputList}
                setGroupInputList={setGroupInputList}
              />
            )}
            <div className="flex justify-between mt-2">
              <span className="font-semibold text-slate-700 text-sm mb-[-1px] border rounded-t-[6px] px-3 py-0.5 bg-gray-200 border-gray-400">
                Option Chain
              </span>
              <span className="font-semibold text-slate-700 text-sm mb-[-1px] border rounded-t-[6px] px-3 py-0.5 bg-gray-200 border-gray-400">
                LTP : {(Ltp && Number(Ltp)?.toFixed(2)) || "-"}
              </span>
            </div>

            <div className="flex w-full items-center gap-2 mb-2 border border-gray-400 bg-white rounded-b-[6px] px-2 py-1.5">
              <div className="flex-1 min-w-[130px]">
                <h5 className="text-[12px] font-semibold uppercase tracking-wide text-slate-500 mb-0.5">
                  Select Index
                </h5>
                <div className="w-full">
                  <Select
                    placeholder="Select Index"
                    maxMenuHeight={170}
                    onChange={(selectedVal) => {
                      if (selectedVal) {
                        atmScriptCode.current = selectedVal.Scripcode;
                        setExchange(selectedVal.exch);
                        setSelectedSymbol([]);
                        setIsSelectedSymbolFlagData({});
                        handleFilter(
                          selectedVal,
                          "option",
                          selectedVal.exch
                        );
                      }
                    }}
                    value={selectedOption.current}
                    options={
                      optionIndexesDropdown?.current.length
                        ? optionIndexesDropdown?.current
                        : indexes
                    }
                    styles={{
                      control: (b) => ({ ...b, minHeight: 32, height: 32, fontSize: 14 }),
                      valueContainer: (b) => ({ ...b, padding: '0 8px', height: 32 }),
                      indicatorsContainer: (b) => ({ ...b, height: 32 }),
                      dropdownIndicator: (b) => ({ ...b, padding: '0 6px' }),
                    }}
                  />
                </div>
              </div>

              <div className="font-bold text-slate-400 text-[11px] mt-3 uppercase">OR</div>

              <div className="flex-1 min-w-[130px]">
                <h5 className="text-[12px] font-semibold uppercase tracking-wide text-slate-500 mb-0.5">
                  Select Symbol
                </h5>
                <div className="w-full">
                  <CustomSelect
                    placeholder="Search Symbol"
                    onChange={async (selectedVal) => {
                      if (selectedVal) {
                        const { label, Exch } = selectedVal;
                        const symbolObj = {
                          label: label,
                          value: label,
                        };
                        setSelectedSymbol([]);
                        setIsSelectedSymbolFlagData({});
                        handleFilter(symbolObj, "symbol", Exch);
                      }
                    }}
                    value={selectedSymbolVal.current}
                    exchangeType={"D"}
                    groupBySymbolName={true}
                  />
                </div>
              </div>

              <div className="font-bold text-transparent text-sm mt-4 uppercase hidden xl:block">|</div>

              <div className="flex-1 min-w-[130px]">
                <h5 className="text-[12px] font-semibold uppercase tracking-wide text-slate-500 mb-0.5">
                  Expiry Date
                </h5>
                <div className="optionsSelect w-full">
                  <Select
                    placeholder="Expiry Date"
                    maxMenuHeight={170}
                    options={ExpiryDropdown.current}
                    value={selectedExpiryVal}
                    onChange={(selectedVal) => {
                      setSelectedSymbol([]);
                      setIsSelectedSymbolFlagData({});
                      setCurrentData((prev) => ({ ...prev, ltp: 0 }));
                      if (
                        selectedExpiryVal &&
                        selectedExpiryVal?.value === selectedVal?.value
                      )
                        return;

                      handleFilter(selectedVal, "expiry");
                    }}
                    styles={{
                      control: (b) => ({ ...b, minHeight: 32, height: 32, fontSize: 14 }),
                      valueContainer: (b) => ({ ...b, padding: '0 8px', height: 32 }),
                      indicatorsContainer: (b) => ({ ...b, height: 32 }),
                      dropdownIndicator: (b) => ({ ...b, padding: '0 6px' }),
                    }}
                  />
                </div>
              </div>
            </div>

            <div className="w-full relative flex-1">
              <div className="w-full h-[45vh] min-h-[200px] border border-gray-400 rounded-[5px] overflow-hidden bg-white">
                <OptionChainTable
                  ref={gridRef}
                  rowData={gridRowdata}
                  onCellValueChanged={onCellValueChanged}
                  atmPrice={atmPrice}
                />
              </div>
            </div>
          </div>

          {/* second column */}
          <div className="flex flex-col w-[540px] gap-2 h-full p-2">
            <section
              className="flex bg-white flex-col border border-gray-400 rounded-[6px] w-full min-h-[220px]"
            >
              <header className="p-2 pb-0 border-b border-gray-400">
                <h3 className="text-sm font-semibold text-wealth-800 pb-1">
                  Last 5 bid / Ask history{" "}
                  {LTPDataValue === "Call_LTP"
                    ? currentData?.call_label
                    : currentData?.put_label}
                  <span className="inline float-right text-xs font-bold text-slate-800">
                    {formatSymbolWithPrice(currentData?.symbol)} LTP:{" "}
                    {currentData?.ltp}
                  </span>
                </h3>
              </header>
              <div className="watchlist_theme overflow-hidden p-0 h-full w-full ag-theme-alpine flex-1">
                <AgGridReact
                  ref={gridRefLastBid}
                  onGridReady={(params) => params.api.setRowData([])}
                  columnDefs={columns}
                  suppressHorizontalScroll={true}
                  domLayout="autoHeight"
                  overlayNoRowsTemplate="NO DATA FOUND"
                  headerHeight={32}
                  rowHeight={30}
                />
              </div>
            </section>

            <section
              className={`${BuyData === 'Buy' ? "bg-green-100/80 border-green-600" : "bg-red-100/80 border-red-600"} border rounded-[6px] bg-white min-w-[280px] w-full overflow-hidden overflow-y-auto [overflow-wrap:break-word]`}
            >
              <div>
                <div className={`border-b px-2 py-1 ${BuyData === 'Buy' ? "border-green-400" : "border-red-400"} font-bold border-b text-wealth-800 w-full flex items-center justify-between`}>
                  <span>Orders Details</span>
                  <span className="text-[13px] font-normal text-slate-800">
                    Lot Size : {currentData?.lotSize || "-"} | LTP:{" "}
                    <span className="font-bold">{currentData?.ltp || "-"}</span>
                  </span>
                </div>

                <div className="items-center px-1 py-1 mt-1">
                  <h3 className="px-2 pb-1 font-sans text-sm font-medium text-[#2C2C2C]">
                    Order Side
                  </h3>
                  <div className="flex flex-wrap gap-3 pl-1 pr-14">
                    <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-slate-300 bg-white px-2 py-1 text-xs font-medium text-slate-800">
                      <input
                        type="radio"
                        name="place-orderside"
                        value="Buy"
                        checked={BuyData === "Buy"}
                        onChange={() => setBuyData("Buy")}
                        className="accent-teal-700"
                      />
                      Buy
                    </label>
                    <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-slate-300 bg-white px-2 py-1 text-xs font-medium text-slate-800">
                      <input
                        type="radio"
                        name="place-orderside"
                        value="Sell"
                        checked={BuyData === "Sell"}
                        onChange={() => setBuyData("Sell")}
                        className="accent-teal-700"
                      />
                      Sell
                    </label>
                  </div>
                </div>

                {/* <div className="mt-1 flex items-center">
                  <h3 className="px-2 font-sans text-sm font-medium text-[#2C2C2C]">
                    Exchange
                  </h3>
                  <div className="flex flex-wrap gap-3 pl-1 pr-14 pt-1">
                    <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-slate-300 bg-white px-2 py-1 text-xs font-medium text-slate-800">
                      <input
                        type="radio"
                        name="place-exchange"
                        value="NSE"
                        checked={exchange === "NSE"}
                        onChange={() => setExchange("NSE")}
                        className="accent-teal-700"
                      />
                      NSE
                    </label>
                    <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-slate-300 bg-white px-2 py-1 text-xs font-medium text-slate-800">
                      <input
                        type="radio"
                        name="place-exchange"
                        value="BSE"
                        checked={exchange === "BSE"}
                        onChange={() => setExchange("BSE")}
                        className="accent-teal-700"
                      />
                      BSE
                    </label>
                  </div>
                </div> */}

                {/* <div className="mt-1 flex items-center">
                  <h3 className="px-2 font-sans text-sm font-medium text-[#2C2C2C]">
                    Quantity
                  </h3>
                  <div className="flex flex-wrap gap-3 pl-1 pr-14 pt-1 items-center">
                    <input
                      className="w-[80px] rounded-[8px] border border-slate-300 bg-white px-2 py-1 text-sm text-slate-900 outline-none transition focus:border-teal-700 focus:ring-1 focus:ring-teal-700/20"
                      placeholder="Qty"
                      type="number"
                      onChange={handleQTY}
                    />
                    <span className="text-xs font-medium text-slate-700 ml-2">Total: {qty * lotSize}</span>
                  </div>
                </div> */}

                <div className="mt-1 px-1 items-center">
                  <h3 className="px-2 pb-1 font-sans text-sm font-medium text-[#2C2C2C]">
                    Type
                  </h3>
                  <div className="-mr-1 flex flex-wrap gap-x-2 gap-y-2 pl-1 pt-1">
                    <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-slate-300 bg-white px-2 py-1 text-xs font-medium text-slate-800">
                      <input
                        type="radio"
                        name="place-delivery-type"
                        value="MKT"
                        checked={deliveryType === "MKT"}
                        onChange={() => {
                          setDeliveryType("MKT");
                        }}
                        className="accent-teal-700"
                      />
                      Limit With LTP
                    </label>
                    <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-slate-300 bg-white px-2 py-1 text-xs font-medium text-slate-800">
                      <input
                        type="radio"
                        name="place-delivery-type"
                        value="LIMIT"
                        checked={deliveryType === "LIMIT" || deliveryType === "Lim"}
                        onChange={() => {
                          setDeliveryType("LIMIT");
                        }}
                        className="accent-teal-700"
                      />
                      LIMIT
                    </label>
                    <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-slate-300 bg-white px-2 py-1 text-xs font-medium text-slate-800">
                      <input
                        type="radio"
                        name="place-delivery-type"
                        value="SLL"
                        checked={deliveryType === "SLL" || deliveryType === "SL"}
                        onChange={() => {
                          setDeliveryType("SLL");
                        }}
                        className="accent-teal-700"
                      />
                      SLL
                    </label>
                  </div>
                </div>

                <div className="mt-1 px-1 items-center">
                  <h3 className="px-2 pb-1 font-sans text-sm font-medium text-[#2C2C2C]">
                    Product
                  </h3>
                  <div className="flex justify-start gap-2 px-1 pt-1">
                    <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-slate-300 bg-white px-2 py-1 text-xs font-medium text-slate-800">
                      <input
                        type="radio"
                        name="place-product"
                        value="NRML"
                        checked={product === "NRML"}
                        onChange={() => setProduct("NRML")}
                        className="accent-teal-700"
                      />
                      NORMAL
                    </label>
                    <label className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-slate-300 bg-white px-2 py-1 text-xs font-medium text-slate-800">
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
                  </div>
                </div>

                <div className="mt-1 grid gap-4 px-2">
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
                      />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium text-slate-700">Trigger Price</label>
                      <input
                        className="w-full rounded-[8px] border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none transition focus:border-teal-700 focus:ring-1 focus:ring-teal-700/20 disabled:bg-slate-100"
                        placeholder="0.00"
                        type="number"
                        disabled={
                          deliveryType === "MKT" || deliveryType === "Lim" || deliveryType === "LIMIT"
                        }
                        onKeyDown={blockInvalidChar}
                        onChange={({ target: { value } }) => {
                          setInputApi("sl_price", "number", value);
                        }}
                      />
                    </div>
                  </div>

                  <div className="grid gap-3 sm:grid-cols-2 mb-2 mt-4">
                    <button
                      type="button"
                      className="rounded-[6px] border border-red-600 bg-white px-3 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
                      onClick={() => {
                        router.push("/equity");
                      }}
                    >
                      Cancel
                    </button>
                    <button
                      type="button"
                      className={`rounded-[6px] px-3 py-2 text-sm font-semibold text-white transition ${BuyData === "Buy" ? "bg-green-600 hover:bg-green-700" : "bg-red-600 hover:bg-red-700"}`}
                      onClick={() => {
                        const isSubmit =
                          isSubmitButtonDisabled.cellValueClicked ||
                          (GroupData === "group"
                            ? isSubmitButtonDisabled.addGroups
                            : isSubmitButtonDisabled.addClients);
                        if (isSubmit) {
                          handleToaster();
                        } else {
                          handleModelOpen();
                        }
                      }}
                    >
                      Place Order
                    </button>
                  </div>
                </div>
              </div>
            </section>
          </div>

          {/* main row */}
        </div>


        <SubmitOptionModel
          modelOption={modelOption}
          processRef={processRef}
          setModelOption={setModelOption}
          dataItem={apiBodyDervatives.current}
          bankdata={
            LTPDataValue === "Call_LTP"
              ? currentData?.call_label
              : currentData?.put_label
          }
          BuyData={BuyData}
          ProductType={product}
          handleSubmit={handleSubmit}
        />
      </div>
    </>
  );
}

