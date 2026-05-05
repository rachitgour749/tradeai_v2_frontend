let MofslOpenApi = require("./MOFSLOPENAPI_V3.1");
let connected = false;
// Refer README for Info
let userID = "";
let password = "";
let PANorDOB = "";
let vendorId = "";
let Apikey = "";
let ApiSecretKey = "";
let clientcode = "";

let totp = ""; //Google Authenticator OTP
let SourceId = "WEB"; //WEB, DESKTOP
let BrowserName = "Chrome";
let BrowserVersion = "104";

// You wil get Your api key from website

let Mofsl = null;
// Set Url for LIVE or UAT Testing
// Enter Base Url
// let Base_Url_Livedata = "https://uatopenapi.motilaloswal.com";
let Base_Url_Livedata = "https://openapi.motilaloswal.com";

//for cash
var scripList = []; //contains list of scrip code
//eg [1234,2343]
var scripSymbolDict = {};
//eg: { 1234:{symbol:Bhartiartl},2343:{symbol:Hdfcbank}}

//for derivatives
var derivativesScripList = [];
var derivativesScripSymbolDict = {};
var derivativesResponse = {};

//for last 5 bids and Ask
var placeOrderSymbolScrip = null;
var placeOrderSymbolExch = null;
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
  FINNIFTY: {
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
  MIDCPNIFTY: {
    Price: 0,
    Prev_Close: 0,
  },
};

//eg: {BhartiART:{price:12,prev_close:11},HDFCBANK:{price:12,prev_close:11}}
function initiateWebsocket(data) {
  // Initialize MofslOpenApi using Apikey and Base_Url, SourceId, BrowserName and BrowserVersion
  Apikey = data.ApiKey;
  ApiSecretKey = data.ApiSecretKey || "";
  userID = data.ClientCode;
  vendorId = data.ClientCode;
  clientcode = data.ClientCode;
  totp = data.Totp;
  password = data.Password;
  PANorDOB = data.PanOrDOB;

  console.log("Websocket [MOSWAL]: initiateWebsocket called with data:", JSON.stringify({
    ApiKey: Apikey,
    ApiSecretKey: ApiSecretKey ? "***SET***" : "***EMPTY***",
    ClientCode: userID,
    PanOrDOB: PANorDOB,
    VendorId: vendorId,
    hasPassword: !!password,
    hasTotp: !!totp
  }));

  console.log("Websocket [MOSWAL]: Creating MofslOpenApi V3.1 instance with 6 params (apikey, baseUrl, sourceId, browserName, browserVersion, apiSecretKey)");
  Mofsl = new MofslOpenApi(
    Apikey,
    Base_Url_Livedata,
    SourceId,
    BrowserName,
    BrowserVersion,
    ApiSecretKey
  );

  console.log("Websocket [MOSWAL]: calling Mofsl.SystemInfo()");
  Mofsl.SystemInfo()
    .then((data) => {
      console.log("Websocket [MOSWAL]: Mofsl.SystemInfo() response:", data);
      //

      Mofsl.setdeviceModel(data.model);
      Mofsl.setManufacture(data.manufacturer);
    })
    .then(() => {
      console.log("Websocket [MOSWAL]: calling Mofsl.GetPublicIP()");
      return Mofsl.GetPublicIP();
    })
    .then((message) => {
      console.log("Websocket [MOSWAL]: Mofsl.GetPublicIP() response:", message);
      return Mofsl.setClientPublicIp(message);
    })
    .then(() => {
      console.log("Websocket [MOSWAL]: calling Mofsl.GetLocationInfo()");
      return Mofsl.GetLocationInfo();
    })
    .then((location) => {
      console.log("Websocket [MOSWAL]: Mofsl.GetLocationInfo() response:", location);
      Mofsl.setLocationInfo(location);
      console.log("Websocket [MOSWAL]: calling Mofsl.Login() with params:", { userID, PANorDOB, vendorId });
      return Mofsl.Login(userID, password, PANorDOB, vendorId, totp);
    })
    .then((message) => {
      console.log("Websocket [MOSWAL]: Mofsl.Login() response:", message);
      if (message.status === "ERROR") {
        process.send({
          type: "connectionConfirmation",
          data: "Failed",
        });
        throw new Error("Login failed: " + message.message);
      } else {
        process.send({
          type: "connectionConfirmation",
          data: "Success",
        });
      }
      return message;
    })
    .then((loginResponse) => {
      // V3.1 SDK: Fetch and set access token after login
      console.log("Websocket [MOSWAL]: calling Mofsl.GetAccessToken()");
      return Mofsl.GetAccessToken();
    })
    .then((accessTokenResponse) => {
      console.log("Websocket [MOSWAL]: Mofsl.GetAccessToken() response:", accessTokenResponse);
      if (accessTokenResponse && accessTokenResponse.data && accessTokenResponse.data.accesstoken) {
        console.log("Websocket [MOSWAL]: calling Mofsl.setAccessToken()");
        return Mofsl.setAccessToken(accessTokenResponse.data.accesstoken);
      } else {
        console.warn("Websocket [MOSWAL]: No access token received, continuing without it");
      }
    })
    .then(() => {
      console.log("Websocket [MOSWAL]: calling Mofsl.GetMaxBroadcastLimit() with params:", { clientcode });
      return Mofsl.GetMaxBroadcastLimit(clientcode);
    })
    .then((limitResponse) => {
      console.log("Websocket [MOSWAL]: Mofsl.GetMaxBroadcastLimit() response:", limitResponse);
      console.log("Websocket [MOSWAL]: calling Mofsl.Broadcast_connect()");
      return Mofsl.Broadcast_connect();
    })
    .then(() => {
      console.log("Websocket: Broadcast connected successfully.");
      connected = true;
      Mofsl.IndexRegister("BSE");
      process.send({
        type: "connectionConfirmation",
        data: "Success",
      });
      return Mofsl.IndexRegister("NSE");
    })
    .catch((e) => {
      console.error("Websocket: Error during initialization or connection:", e);
      process.send({
        type: "connectionConfirmation",
        data: "Failed",
      });
    });
  Mofsl.onBroadcast("tick", onBroadcastResponse);
  Mofsl.on("error", (err) => {
    console.error("Websocket Error event triggered:", err);
  });
  Mofsl.on("connect", () => {
    console.log("Websocket connected event triggered");
  });
  Mofsl.on("disconnect", () => {
    console.log("Device disconnected");
    // Add any additional disconnect handling code here
  });
}

function onBroadcastResponse(message) {
  console.log("Websocket Broadcast Response Received:", message);
  process.send({ type: "LIVE_DATA", broker: "MOSWAL", data: message });
  if (message.Type === "Index") {
    if (message["ScripCode"] === 26000) {
      symbolResponse["NIFTY"]["Price"] = parseFloat(message.Rate);
    }
    if (message["ScripCode"] === 26009) {
      symbolResponse["BANKNIFTY"]["Price"] = parseFloat(message.Rate);
    }
    if (message["ScripCode"] === 26037) {
      symbolResponse["FINNIFTY"]["Price"] = parseFloat(message.Rate);
    }
    if (message["ScripCode"] === 26074) {
      symbolResponse["MIDCPNIFTY"]["Price"] = parseFloat(message.Rate);
    }
    if (message["ScripCode"] === 999901) {
      symbolResponse["SENSEX"]["Price"] = parseFloat(message.Rate);
    }

    process.send({ type: "LTP", data: symbolResponse }); //contains cash and indexs data
    process.send({ type: "DERIVATIVES", data: derivativesResponse }); //contains derivatives data
  } else if (message.Type === "LTP") {
    const ltp = parseFloat(message.LTP_Rate);
    const scripcode = message.ScripCode;
    //console.log("LTP Data :", message);
    if (scripcode === 439829) {
      //17 Jan 2025
      // symbolResponse["CRUDEOIL"]["Price"] = ltp;
      // process.send({ type: "LTP", data: symbolResponse });
    }
    //if receiving the cash ltp
    if (scripList.includes(scripcode)) {
      let symbol = scripSymbolDict[scripcode]["symbol"];
      symbolResponse[symbol]["Scripcode"] = scripcode;
      symbolResponse[symbol]["Price"] = ltp;
      symbolResponse[symbol]["Prev_Qty"] = symbolResponse[symbol]["Qty"];
      symbolResponse[symbol]["Qty"] = message.LTP_Qty;
      symbolResponse[symbol]["Volume"] = message.LTP_Cumulative_Qty;
      symbolResponse[symbol]["Average"] = message.LTP_AvgTradePrice;
      symbolResponse[symbol]["Time"] = message.Time.split(" ")[1];
    }
    //if receiving the derivatives ltp
    if (derivativesScripList.includes(scripcode)) {
      let symbol = derivativesScripSymbolDict[scripcode]["symbol"];
      derivativesResponse[symbol]["Price"] = ltp;
      derivativesResponse[symbol]["oi"] = message.LTP_Open_Interest;
      //console.log("Derivatives Data : ", derivativesResponse);
    }
    process.send({ type: "LTP", data: symbolResponse });
    process.send({ type: "DERIVATIVES", data: derivativesResponse });
  } else if (message.Type === "MarketDepth") {
    if (placeOrderSymbolScrip === message.ScripCode && placeOrderSymbolScrip) {
      const bidAsk = {
        BidRate: message.BidRate,
        BidQty: message.BidQty,
        AskRate: message.OfferRate,
        AskQty: message.OfferQty,
        ScripCode: message.ScripCode,
      };
      if (last5BidAsk.length >= 5) {
        last5BidAsk.shift();
      }
      last5BidAsk.push(bidAsk);
      process.send({ type: "BidAsk", data: last5BidAsk });
    }
    // process.send({ hello: message });
  } else if (message.Type === "DayOHLC") {
    //
    const symbol = scripSymbolDict[message.ScripCode]?.symbol;
    process.send({
      type: "DayOHLC",
      data: { [symbol]: parseFloat(message.PrevDayClose) },
    });
    //symbolResponse[symbol]["Prev_Close"] = parseFloat(message.PrevDayClose);
  } else if (message.Type === "DPR") {
    //
    if (placeOrderSymbolScrip === message.ScripCode && placeOrderSymbolScrip) {
      const UpperCircuit = message.UpperCktLimit;
      const LowerCircuit = message.LowerCktLimit;
      process.send({
        type: "DPR",
        data: {
          UpperCircuit: UpperCircuit,
          LowerCircuit: LowerCircuit,
        },
      });
    }
  } else if (message.Type === "OpenInterest") {
    //
  } else {
    //
  }
}

//condition and checks before registering a symbol
const registerScripcode = (msg) => {
  if (!msg.data || !Array.isArray(msg.data)) {
    console.warn("Websocket [MOSWAL]: registerScripcode received non-array msg.data:", typeof msg.data, msg.data);
    return;
  }
  msg.data.forEach((symbolItem) => {
    const scripcode = symbolItem.Scripcode;
    const exch = symbolItem.Exch;
    const exchType = symbolItem.ExchType;
    let symbol = symbolItem?.label || symbolItem.value;
    if (msg.placeOrderSymbol) {
      //for last 5 bid/ask
      placeOrderSymbolScrip = scripcode;
      placeOrderSymbolExch = exchType;
    }

    //for cash
    if (scripcode && !scripList.includes(scripcode)) {
      scripList.push(scripcode);
      scripSymbolDict[scripcode] = {
        symbol: symbol,
      };
      symbolResponse[symbol] = {
        Price: 0,
        Prev_Close: 0,
      };

      //saving place order scripcode
      Mofsl.Register(exch, exchType, scripcode);
    }

    //for derivatives
    if (
      scripcode &&
      !derivativesScripList.includes(scripcode) &&
      exchType == "DERIVATIVES"
    ) {
      derivativesScripList.push(scripcode);
      derivativesScripSymbolDict[scripcode] = {
        symbol: symbol,
      };
      derivativesResponse[symbol] = {
        Price: 0,
        Prev_Close: 0,
      };
      //saving place order scripcode
      Mofsl.Register(exch, exchType, scripcode);
    }
  });
};

const unRegisterScripcode = (msg) => {
  if (!msg.data || !Array.isArray(msg.data)) {
    console.warn("Websocket [MOSWAL]: unRegisterScripcode received non-array msg.data:", typeof msg.data, msg.data);
    return;
  }
  msg.data.forEach((symbolItem) => {
    const scripcode = symbolItem.Scripcode;
    const exch = symbolItem.Exch;
    const exchType = symbolItem.ExchType || "CASH";

    if (scripcode) {
      // Remove from lists
      const cashIdx = scripList.indexOf(scripcode);
      if (cashIdx > -1) scripList.splice(cashIdx, 1);
      
      const derIdx = derivativesScripList.indexOf(scripcode);
      if (derIdx > -1) derivativesScripList.splice(derIdx, 1);

      console.log(`Websocket [MOSWAL]: UnRegistering ${scripcode} (${exch}, ${exchType})`);
      Mofsl.UnRegister(exch, exchType, scripcode);
    }
  });
};

process.on("message", function (msg) {
  try {
    if (msg.action === "initiate") {
      initiateWebsocket(msg.data);
    }
    if (msg.action === "register") {
      if (connected) registerScripcode(msg);
    }
    if (msg.action === "unregister") {
      if (connected) {
        if (msg.data) {
          unRegisterScripcode(msg);
        } else if (msg.scripcode) {
          Mofsl.UnRegister("BSE", "CASH", msg.scripcode);
        }
      }
    }
  } catch (e) {
    console.error("Websocket [MOSWAL]: Error handling message:", msg.action, e);
  }
});

