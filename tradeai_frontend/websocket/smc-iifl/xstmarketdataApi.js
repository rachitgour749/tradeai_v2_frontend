var XtsMarketDataAPI = require("xts-marketdata-api").XtsMarketDataAPI;
var XtsMarketDataWS = require("xts-marketdata-api").WS;

//xtsInteractive for API calls and xtsMarketDataWS for events related functionalities
var xtsMarketDataAPI = null;
var xtsMarketDataWS = null;
let connected = false;

//datastructures

//for cash
var scripList = []; //contains list of scrip code
//eg [1234,2343]
var scripSymbolDict = {};
//eg: { 1234:{symbol:Bhartiartl},2343:{symbol:Hdfcbank}}

//for derivatives
var derivativesScripList = [];
var derivativesScripSymbolDict = {};
var derivativesResponse = {};
var placeOrderSymbolExch = "";

//for last 5 bids and Ask
var placeOrderSymbolScrip = null;
var last5BidAsk = [];
//response for cash and indexes to place order and dashboard screen
var symbolResponse = {
  NIFTY: {
    Price: 0,
    Prev_Close: 0,
    Qty: 0,
  },
  BANKNIFTY: {
    Price: 0,
    Prev_Close: 0,
    Qty: 0,
  },
  SENSEX: {
    Price: 0,
    Prev_Close: 0,
    Qty: 0,
  },
  CRUDEOIL: {
    Price: 0,
    Prev_Close: 0,
  },
};
const initiateWebsocket = async (data) => {
  let secretKey = data?.secretKey;
  let appKey = data?.ApiKey;
  let source = data?.source;
  let url = data?.url;
  let userID = null;
  //creating the instance of XTSRest
  xtsMarketDataAPI = new XtsMarketDataAPI(url);

  //calling the logIn API
  var loginRequest = {
    secretKey,
    appKey,
  };

  let logIn = await xtsMarketDataAPI.logIn(loginRequest);

  // checking for valid loginRequest
  if (logIn && logIn.type == xtsMarketDataAPI.responseTypes.success) {
    //creating the instance of xtsMarketDataWS
    userID = logIn.result.userID;
    xtsMarketDataWS = new XtsMarketDataWS(url);

    //Instantiating the socket instance
    var socketInitRequest = {
      userID: logIn.result.userID,
      publishFormat: "JSON",
      broadcastMode: "Full",
      token: logIn.result.token, // Token Generated after successful LogIn
    };
    xtsMarketDataWS.init(socketInitRequest);
    //Registering the socket Events
    await registerEvents();
    //registering the default indexes
    registerDefaultSymbols();
  } else {
    //In case of failure
    process.send({
      type: "connectionConfirmation",
      data: "Failed",
    });
  }
};
// initiateWebsocket();

//registering the symbols to get the live
async function registerDefaultSymbols() {
  // get enums of application
  await clientConfig();

  let subscriptionRequest = {
    instruments: [
      {
        exchangeSegment: xtsMarketDataAPI.exchangeSegments.NSECM, //nifty
        exchangeInstrumentID: 26000,
      },
      {
        exchangeSegment: xtsMarketDataAPI.exchangeSegments.NSECM, //BANKNIFTY
        exchangeInstrumentID: 26001,
      },
      {
        exchangeSegment: xtsMarketDataAPI.exchangeSegments.NSECM, //MIDCPNIFTY
        exchangeInstrumentID: 26074,
      },
      {
        exchangeSegment: xtsMarketDataAPI.exchangeSegments.NSECM, //FINNIFTY
        exchangeInstrumentID: 26037,
      },
      {
        exchangeSegment: xtsMarketDataAPI.exchangeSegments.BSECM, //sensex
        exchangeInstrumentID: 26065,
      },
      // {
      //   exchangeSegment: xtsMarketDataAPI.exchangeSegments.MCXFO, //sensex
      //   exchangeInstrumentID: 439829,
      // },
    ],
    xtsMessageCode: 1502,
  };
  // subscribe instrument to get market data
  let instrument = await subscription(subscriptionRequest);
  if (instrument) {
  }
}

const getInstrument = (scripcode, exch, exchType) => {
  let instrument = {
    exchangeSegment: null,
    exchangeInstrumentID: scripcode,
  };

  if (exch == "NSE" && exchType == "CASH") {
    instrument.exchangeSegment = xtsMarketDataAPI?.exchangeSegments?.NSECM;
  }

  if (exch == "BSE" && exchType == "CASH") {
    instrument.exchangeSegment = xtsMarketDataAPI?.exchangeSegments?.BSECM;
  }

  if (exch == "NSE" && exchType == "DERIVATIVES") {
    instrument.exchangeSegment = xtsMarketDataAPI?.exchangeSegments?.NSEFO;
  }

  if (exch == "BSE" && exchType == "DERIVATIVES") {
    instrument.exchangeSegment = xtsMarketDataAPI?.exchangeSegments?.BSEFO;
  }

  if (exch == "MCX" && exchType == "DERIVATIVES") {
    instrument.exchangeSegment = xtsMarketDataAPI?.exchangeSegments?.MCXFO;
  }

  return instrument;
};

//registering the symbols to get the live
async function registerSymbols(msg) {
  // get enums of application
  await clientConfig();

  let subscriptionRequest = {
    instruments: [],
    xtsMessageCode: 1502,
  };
  console.log("Stock to subscribe : ", msg);
  if (msg.length > 0) {
    placeOrderSymbolScrip = msg.data[0]["Scripcode"];
    placeOrderSymbolExch = msg.data[0]["ExchType"];
  }
  msg.data.forEach((symbolItem) => {
    const scripcode = symbolItem.Scripcode;
    const exch = symbolItem.Exch;
    const exchType = symbolItem.ExchType;
    let symbol = symbolItem.value;

    //caching data for cash
    if (scripcode && !scripList.includes(scripcode) && exchType == "CASH") {
      subscriptionRequest.instruments.push(
        getInstrument(scripcode, exch, exchType)
      );
      scripList.push(scripcode);
      scripSymbolDict[scripcode] = {
        symbol: symbol,
      };
      symbolResponse[symbol] = {
        Price: 0,
        Prev_Close: 0,
      };
    }
    //for derivatives
    else if (
      scripcode &&
      !derivativesScripList.includes(scripcode) &&
      exchType == "DERIVATIVES"
    ) {
      subscriptionRequest.instruments.push(
        getInstrument(scripcode, exch, exchType)
      );
      derivativesScripList.push(scripcode);
      derivativesScripSymbolDict[scripcode] = {
        symbol: symbol,
      };
      derivativesResponse[symbol] = {
        Price: 0,
        Prev_Close: 0,
      };
    }
    //already reistered
    else {
    }
  });
  // subscribe instrument to get market data
  if (subscriptionRequest.instruments.length > 0) {
    const instrument = await subscription(subscriptionRequest);
    await registerForOI(subscriptionRequest.instruments);
  }
}

//unregistering the symbol
async function unregisterSymbols(msg) {
  // get enums of application
  await clientConfig();

  let unSubscriptionRequest = {
    instruments: [],
    xtsMessageCode: 1502,
  };
  if (msg.placeOrderSymbol) {
    placeOrderSymbolScrip = null;
  }
  msg.data.forEach((symbolItem) => {
    const scripcode = symbolItem.Scripcode;
    const exch = symbolItem.Exch;
    const exchType = symbolItem.ExchType;
    let symbol = symbolItem.value;

    unSubscriptionRequest.instruments.push(
      getInstrument(scripcode, exch, exchType)
    );
    //caching data for cash
    if (scripcode && !scripList.includes(scripcode) && exchType == "CASH") {
      //index to be deleted
      let index = scripList.indexOf(scripcode);
      if (index > -1) {
        // only splice array when item is found
        scripList.splice(index, 1); // 2nd parameter means remove one item only
      }
      delete scripSymbolDict[scripcode];
      delete symbolResponse[symbol];
    }
    //for derivatives
    else if (
      scripcode &&
      !derivativesScripList.includes(scripcode) &&
      exchType == "DERIVATIVES"
    ) {
      //index to be deleted
      let index = derivativesScripList.indexOf(scripcode);
      if (index > -1) {
        // only splice array when item is found
        derivativesScripList.splice(index, 1); // 2nd parameter means remove one item only
      }
      delete derivativesScripSymbolDict[scripcode];
      delete derivativesResponse[symbol];
    }
    //already reistered
    else {
    }
  });

  // subscribe instrument to get market data

  const instrument = await unSubscription(unSubscriptionRequest);
  if (instrument) {
  }
}

//checking ltps
const checkIndex = (scripcode, ltp) => {
  if (scripcode === 26000) {
    symbolResponse["NIFTY"]["Price"] = parseFloat(ltp);
  }
  if (scripcode === 26085) {
    symbolResponse["FINNIFTY"]["Price"] = parseFloat(ltp);
  }
  if (scripcode === 26082) {
    symbolResponse["MIDCPNIFTY"]["Price"] = parseFloat(ltp);
  }
  if (scripcode === 26065) {
    symbolResponse["SENSEX"]["Price"] = parseFloat(ltp);
  }
  if (scripcode === 26001) {
    symbolResponse["BANKNIFTY"]["Price"] = parseFloat(ltp);
  }

  if (scripcode === 439829) {
    // symbolResponse["CRUDEOIL"]["Price"] = parseFloat(ltp);
  }
  if (scripcode === 26000) {
    process.send({ type: "LTP", data: symbolResponse });
    process.send({ type: "DERIVATIVES", data: derivativesResponse });
  }
};

const last5bidasks = (data) => {
  let scripcode = data.ExchangeInstrumentID;
  let last5BidAsk = [];
  let bids = data.Bids;
  let asks = data.Asks;
  bids.forEach((bid, idx) => {
    last5BidAsk.push({
      ScripCode: scripcode,
      sno: idx + 1,
      BidRate: bid.Price,
      BidQty: bid.TotalOrders,
    });
  });
  asks.forEach((ask, idx) => {
    last5BidAsk[idx]["AskQty"] = ask.TotalOrders;
    last5BidAsk[idx]["AskRate"] = ask.Price;
  });
  if (placeOrderSymbolExch === "CASH") {
    process.send({ type: "BidAsk", data: last5BidAsk });
  }
  if (placeOrderSymbolExch === "DERIVATIVES") {
    process.send({ type: "BidAsk", data: last5BidAsk });
  }
};
const fillDataSend = (type, data) => {
  let scripcode = data.ExchangeInstrumentID;
  switch (type) {
    case "market_depth":
      let ltp = data.Touchline.LastTradedPrice;
      let volume = data.Touchline.TotalTradedQuantity;
      //
      checkIndex(scripcode, ltp);
      //if receiving the cash ltp
      if (scripcode === placeOrderSymbolScrip) {
        last5bidasks(data);
      }
      if (scripList.includes(scripcode)) {
        let symbol = scripSymbolDict[scripcode]["symbol"];
        symbolResponse[symbol]["Price"] = ltp;
        symbolResponse[symbol]["Qty"] = data.Touchline.LastTradedQunatity;
        symbolResponse[symbol]["Volume"] = volume;
        symbolResponse[symbol]["Average"] = data.Touchline.AverageTradedPrice;
        symbolResponse[symbol]["Open"] = data.Touchline.Open;
        symbolResponse[symbol]["High"] = data.Touchline.High;
        symbolResponse[symbol]["Low"] = data.Touchline.Low;
        symbolResponse[symbol]["Close"] = data.Touchline.Close;

        const dateObj = new Date(data.Touchline.LastTradedTime);
        const hours = dateObj.getUTCHours().toString().padStart(2, "0");
        const minutes = dateObj.getUTCMinutes().toString().padStart(2, "0");
        const seconds = dateObj.getUTCSeconds().toString().padStart(2, "0");
        const time = `${hours}:${minutes}:${seconds}`;
        symbolResponse[symbol]["Time"] = time;
      }
      //if receiving the derivatives LTP
      if (derivativesScripList.includes(scripcode)) {
        let symbol = derivativesScripSymbolDict[scripcode]["symbol"];
        derivativesResponse[symbol]["Price"] = ltp;
        derivativesResponse[symbol]["volume"] = volume;
        process.send({ type: "DERIVATIVES", data: derivativesResponse });
      }
      break;
    case "open_interest":
      if (derivativesScripList.includes(scripcode)) {
        let symbol = derivativesScripSymbolDict[scripcode]["symbol"];
        derivativesResponse[symbol]["oi"] = data.OpenInterest;
      }
      break;
    default:
      break;
  }
};

var subscription = async function (subscriptionRequest) {
  let response = await xtsMarketDataAPI.subscription(subscriptionRequest);
  return response;
};

var clientConfig = async function () {
  let response = await xtsMarketDataAPI.clientConfig();

  return response;
};
//unsubscribe intruments
var unSubscription = async function (unSubscriptionRequest) {
  let response = await xtsMarketDataAPI.unSubscription(unSubscriptionRequest);

  return response;
};

var logOut = async function () {
  let response = await xtsMarketDataAPI.logOut();
  return response;
};

var registerEvents = async function () {
  //instantiating the listeners for all event related data

  //"connect" event listener
  xtsMarketDataWS.onConnect((connectData) => {
    connected = true;

    process.send({
      type: "connectionConfirmation",
      data: "Success",
    });
  });

  //"joined" event listener
  xtsMarketDataWS.onJoined((joinedData) => {});

  //"error" event listener
  xtsMarketDataWS.onError((errorData) => {
    console.log(errorData);
  });
  const dataMapper = (type, data) => {
    if (data && type === "market_depth") {
      const liveData = {};
      liveData.Type = "MarketDepth";
      liveData.ScripCode = data.ExchangeInstrumentID;
      liveData.LTT = data.Touchline.LastTradedTime;

      const dateObj = new Date(data.Touchline.LastTradedTime);
      const hours = dateObj.getUTCHours().toString().padStart(2, "0");
      const minutes = dateObj.getUTCMinutes().toString().padStart(2, "0");
      const seconds = dateObj.getUTCSeconds().toString().padStart(2, "0");
      const time = `${hours}:${minutes}:${seconds}`;
      liveData.Time = time;

      liveData.EpochTime = data.ExchangeTimeStamp;
      liveData.LTP = data.Touchline.LastTradedPrice;
      liveData.LTQ = data.Touchline.LastTradedQunatity;
      liveData.Volume = data.Touchline.TotalTradedQuantity;
      liveData.Average = data.Touchline.AverageTradedPrice;
      //liveData.UpperCktLimit = data.;
      //liveData.LowerCktLimit = data.;
      liveData.BidRate = data.Touchline.BidInfo?.Price;
      liveData.BidQty = data.Touchline.BidInfo?.Size;
      liveData.BidOrder = data.Touchline.BidInfo.TotalOrders;
      liveData.OfferRate = data.Touchline.AskInfo?.Price;
      liveData.OfferQty = data.Touchline.AskInfo.Size;
      liveData.OfferOrder = data.Touchline.AskInfo?.TotalOrders;
      //liveData.Level = data.;
      liveData.Open = data.Touchline.Open;
      liveData.High = data.Touchline.High;
      liveData.Low = data.Touchline.Low;
      liveData.PrevDayClose = data.Touchline.Close;
      liveData.Bids = data.Bids;
      liveData.Asks = data.Asks;
      process.send({ type: "LIVE_DATA", broker: "IIFL", data: liveData });
    } else if (data && type === "open_interest") {
      const liveData = {};
      liveData.Type = "OpenInterest";
      liveData.ScripCode = data.ExchangeInstrumentID;
      liveData.OpenInterest = data.OpenInterest;
      process.send({ type: "LIVE_DATA", broker: "IIFL", data: liveData });
    }
  };

  //"marketDepthEvent" event listener
  xtsMarketDataWS.onMarketDepthEvent((marketDepthData) => {
    fillDataSend("market_depth", marketDepthData);
    dataMapper("market_depth", marketDepthData);
    // if (scripList.includes(marketDepthData.ExchangeInstrumentID))
    //   console.log("Live market data :", marketDepthData);
  });

  //"openInterestEvent" event listener
  xtsMarketDataWS.onOpenInterestEvent((openInterestData) => {
    fillDataSend("open_interest", openInterestData);
    dataMapper("open_interest", openInterestData);
  });

  //"disconnect" event listener
  xtsMarketDataWS.onDisconnect((disconnectData) => {
    connected = false;
  });

  //"indexDataEvent" event listener
  xtsMarketDataWS.onIndexDataEvent((indexData) => {});

  //"marketDepth100Event" event listener
  xtsMarketDataWS.onMarketDepth100Event((marketDepth100Data) => {});

  //"instrumentPropertyChangeEvent" event listener
  xtsMarketDataWS.onInstrumentPropertyChangeEvent((propertyChangeData) => {
    //
  });

  //"candleDataEvent" event listener
  xtsMarketDataWS.onCandleDataEvent((candleData) => {});

  // //"logout" event listener
  xtsMarketDataWS.onLogout((logoutData) => {});
};

process.on("message", function (msg) {
  if (msg.action === "initiate") {
    try {
      initiateWebsocket(msg.data);
    } catch (e) {}
  }
  if (msg.action === "register") {
    if (connected) registerSymbols(msg);
  }
  if (msg.action === "unregister") {
    if (connected) unregisterSymbols(msg);
  }
});

const registerForOI = async (instruments) => {
  let subscriptionRequest = {
    instruments,
    xtsMessageCode: 1510,
  };

  // subscribe instrument to get market data
  if (subscriptionRequest.instruments.length > 0) {
    const instrument = await subscription(subscriptionRequest);
    if (instrument) {
    }
  }
};
