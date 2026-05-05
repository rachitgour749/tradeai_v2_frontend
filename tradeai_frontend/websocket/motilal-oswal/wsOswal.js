let MofslOpenApi = require("./MOFSLOPENAPI_V3.1");
let connected = false;
// Refer README for Info
let userID = "";
// let userID = "SRKH1298";
// let password = "Wealth@123";
let password = "";
// let PANorDOB = "10/09/1975";
let PANorDOB = "";
// let vendorId = "SRKH1298";
let vendorId = "";
// let Apikey = "b0kcmiw030zpv1umboqj";
let Apikey = "";
// let clientcode = "SRKH1298";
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

const initiateWebsocket = async (data) => {
  // Initialize MofslOpenApi using Apikey and Base_Url, SourceId, BrowserName and BrowserVersion
  Apikey = data.ApiKey;
  userID = data.ClientCode;
  vendorId = data.ClientCode;
  clientcode = data.ClientCode;
  totp = data.Totp;
  password = data.Password;
  PANorDOB = data.PanOrDOB;

  Mofsl = new MofslOpenApi(
    Apikey,
    Base_Url_Livedata,
    SourceId,
    BrowserName,
    BrowserVersion
  );

  Mofsl.SystemInfo()
    .then((data) => {
      //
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
      return Mofsl.Login(userID, password, PANorDOB, vendorId, totp);
    })
    .then((message) => {
      if (message.status === "ERROR") {
        process.send({
          type: "connectionConfirmation",
          data: "Failed",
        });
      } else {
        process.send({
          type: "connectionConfirmation",
          data: "Success",
        });
      }
    })
    .then((message) => {
      //
      // return Mofsl.verifyotp(otp);
    })
    .then((message) => {
      //
      return Mofsl.GetMaxBroadcastLimit(clientcode);
    })
    .then(() => {
      return Mofsl.Broadcast_connect();
    })
    .then(() => {
      connected = true;
      Mofsl.IndexRegister("BSE");
      Mofsl.Register("MCX", "DERIVATIVES", 427034);
      process.send({
        type: "connectionConfirmation",
        data: "Success",
      });
      return Mofsl.IndexRegister("NSE");
    })
    .catch((e) => {
      process.send({
        type: "connectionConfirmation",
        data: "Failed",
      });
    });
  Mofsl.onBroadcast("tick", onBroadcastResponse);
};
