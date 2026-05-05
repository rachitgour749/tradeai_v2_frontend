let MofslOpenApi = require("./motilal-oswal//MOFSLOPENAPI_V2.2");
let Mofsl = null;
const Base_Url_Livedata = "https://openapi.motilaloswal.com";
let CurrentSelectedBroker = null;
/*****************************************************************************
 This function is used to connect with respective broker websocket on 
 the basis of user request
******************************************************************************/
const Connect = (param) => {
  if (param.broker === "MOSWAL") {
    CurrentSelectedBroker = param.broker;
    let data = param.data;
    if (!data) {
      console.error("No credentials provided for MOSWAL connection");
      return;
    }
    Mofsl = new MofslOpenApi(
      data.Apikey,
      Base_Url_Livedata,
      data.SourceId,
      data.BrowserName,
      data.BrowserVersion
    );

    Mofsl.SystemInfo()
      .then((data) => {
        Mofsl.setdeviceModel(data.model);
        Mofsl.setManufacture(data.manufacturer);
      })
      .then(() => {
        return Mofsl.GetPublicIP();
      })
      .then((message) => {
        return Mofsl.setClientPublicIp(message);
      })
      .then(() => {
        return Mofsl.GetLocationInfo();
      })
      .then((location) => {
        Mofsl.setLocationInfo(location);
        return Mofsl.Login(
          data.userID,
          data.password,
          data.PANorDOB,
          data.vendorId,
          data.totp
        );
      })
      .then((message) => {
        CurrentSelectedBroker = message.status = "SUCCESS" ? param.broker : "";
        //console.log("Current Selected Broker : ", CurrentSelectedBroker);
      })
      .then((message) => {
        // return Mofsl.verifyotp(otp);
      })
      .then((message) => {
        return Mofsl.GetMaxBroadcastLimit(data.clientcode);
      })
      .then(() => {
        return Mofsl.Broadcast_connect();
      })
      .then(() => {
        //Stock register to get live data
        //Mofsl.IndexRegister("NSE");
        //Mofsl.Register("MCX", "DERIVATIVES",260604);
      })
      .catch((e) => {
        console.log("Error :>", e);
      });
    Mofsl.onBroadcast("tick", onBroadcastResponse);
  }

  if (
    param.broker === "IIFL" ||
    param.broker === "SMC" ||
    param.broker === "FPAISA"
  ) {
  }
};

/*****************************************************************************
 This function is used to disconnect the respective broker websocket on 
 the basis of user request
******************************************************************************/
const Disconnect = (param) => {
  Mofsl.BroadcastLogout();
};

/*****************************************************************************
 This function is used to register symbol with help of scrip code
 param : {exchange : 'NSE', exchangeType : 'CASH / DERIVATIVES', scripCode: 58492} 
 socket.IndexRegister("NSE");
 socket.Register("NSE", "DERIVATIVES", 58492 );

******************************************************************************/
const Register = (param) => {
  Mofsl.Register(param.exchange, param.exchangeType, param.scripCode);
};

/*****************************************************************************
 This function is used to un register symbol with help of scrip code
 param : {exchange : 'NSE', exchangeType : 'CASH / DERIVATIVES', scripCode: 58492} 
 socket.IndexUnregister("NSE");
******************************************************************************/
const Unregister = (param) => {};

/*****************************************************************************
 This function is used to receive request from frontend 
******************************************************************************/
process.on("message", function (msg) {
  //Received data from user
  console.log("Received request :", msg);
  if (msg.type === "CONNECT") Connect(msg);

  if (msg.type === "DISCONNECT") Disconnect(msg.data);

  if (msg.type === "REGISTER") Register(msg.data);

  if (msg.type === "UNREGISTER") Unregister(msg.data);
});

/*****************************************************************************
 Function is used to receive websocket response
 Response {type:LTP/MARKET_DEPTH/DPR, scripCode:11111, broker: MOSWAL/IIFL/SMC etc, data:<respective data>}; 
******************************************************************************/
let liveFeed = { type: null, scripCode: null, broker: null, data: null };
const onBroadcastResponse = (msg) => {
  liveFeed = {
    type: msg.Type,
    scripCode: msg.ScripCode,
    broker: CurrentSelectedBroker,
  };
  liveFeed.exchange = msg.Exchange;
  liveFeed.time = msg.Time;
  liveFeed.epochTime = msg.EpochTime;

  switch (msg.Type) {
    case "Index":
      liveFeed.data = { ltp: msg.Rate };
      console.log(
        "Index :: ",
        `Srip Code : ${msg.ScripCode}, Rate :${msg.Rate}`
      );
      break;
    case "LTP":
      liveFeed.data = {
        ltp: msg.LTP_Rate,
        ltpQty: msg.LTP_Qty,
        ltpCumulativeQty: msg.LTP_Cumulative_Qty,
        ltpAvgTradePrice: msg.LTP_AvgTradePrice,
        ltpOpenInterest: msg.LTP_Open_Interest,
      };
      break;
    case "MarketDepth":
      liveFeed.data = {
        bidRate: msg.BidRate,
        bidQty: msg.BidQty,
        bidOrder: msg.BidOrder,
        offerRate: msg.OfferRate,
        offerQty: msg.OfferQty,
        offerOrder: msg.OfferOrder,
        level: msg.Level,
      };
      break;
    case "DayOHLC":
      liveFeed.data = {
        open: msg.Open,
        high: msg.High,
        low: msg.Low,
        prevDayClose: msg.PrevDayClose,
      };
      break;
    case "DPR":
      liveFeed.data = {
        upperCktLimit: msg.UpperCktLimit,
        lowerCktLimit: msg.LowerCktLimit,
      };
      break;
    case "OpenInterest":
      liveFeed.data = msg;
      break;
    default:
      liveFeed.data = msg;
  }
  //console.log("Main broadcast data : ", liveFeed)
  //To send on frontend
  process.send({ status: "Success", data: liveFeed });
};
