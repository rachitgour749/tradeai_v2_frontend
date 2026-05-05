const retrieveStore = require("./store/retrieveStore");
const outerHelpers = require("./outerHelpers");
const xlsx = require("xlsx");
const fetch = require("node-fetch");
const fs = require("fs");
const os = require("os");
const path = require("path");
import { appendFileSync } from "fs";

import axios from "axios";

export const clientHeaderExcel = [
  "Client ID",
  "ClientName",
  "Broker",
  "ApiKey",
  "SecretKey",
  "Password",
  "DOB",
  "TOTP",
  "AppName",
  "AppSource",
  "PIN",
  "Email",
  "EncKey",
  "UserId",
  "IsActiveWebSocket",
  "MarketSecretKey",
  "MarketApiKey",
  "consumerKey",
  "mobileNumber",
  "UCC",
  "MPIN",
  "PAN",
  "proxy_ip",
  "port",
  "proxy_username",
  "proxy_password",

  // "Client ID",
  // "ClientName",
  // "Broker",
  // "apiKey",
  // "secretKey",
  // "password",
  // "dob",
  // "totp",
  // "appName",
  // "appSource",
  // "pin",
  // "email",
  // "encKey",
  // "userId",
  // "isActiveWebSocket",
  // "marketSecretKey",
  // "marketApiKey",
];

const formattedFields = {
  "Client ID": "Client ID",
  ClientName: "ClientName",
  Broker: "Broker",
  ApiKey: "apiKey",
  SecretKey: "secretKey",
  Password: "password",
  DOB: "dob",
  TOTP: "totp",
  AppName: "appName",
  AppSource: "appSource",
  PIN: "pin",
  Email: "email",
  EncKey: "encKey",
  UserId: "userId",
  IsActiveWebSocket: "isActiveWebSocket",
  MarketSecretKey: "marketSecretKey",
  MarketApiKey: "marketApiKey",
  consumerKey: "consumerKey",
  mobileNumber: "mobileNumber",
  UCC: "ucc",
  MPIN: "mpin",
  PAN: "PAN",
  proxy_ip: "proxy_ip",
  port: "port",
  proxy_username: "proxy_username",
  proxy_password: "proxy_password",
};

export const clientColkeysExcel = [
  "Client ID",
  "ClientName",
  "Broker",
  "apiKey",
  "secretKey",
  "password",
  "dob",
  "totp",
  "appName",
  "appSource",
  "pin",
  "email",
  "encKey",
  "userId",
  "isActiveWebSocket",
  "marketSecretKey",
  "marketApiKey",
];

const orderClientIDs = (returnData) => {
  returnData.rows.forEach((clientData, idx) => {
    returnData.rows[idx]["id"] = idx + 1;
  });

  return returnData;
};
//reading the excel sheet data
const getClientSheet = (path) => {
  let workbook = xlsx.readFile(path);
  let worksheet = workbook.Sheets[workbook.SheetNames[0]];
  let range = worksheet["!ref"];
  let decodedRange = xlsx.utils.decode_range(range);

  return [decodedRange, worksheet];
};

//sanitize api body as per broker
const sanitizeApiBody = (apiData, rowData) => {
  if (rowData["Broker"] == "MOSWAL") {
    delete apiData.secretKey;

    //Bello column are only required in case of 5 Paisa Broker
    delete apiData.appSource;
    delete apiData.appName;
    delete apiData.encKey;
    delete apiData.pin;
    // delete apiData.email;
    delete apiData.userId;
  } else if (rowData["Broker"] == "SMC" || rowData["Broker"] == "IIFL") {
    delete apiData.dob;
    delete apiData.password;
    delete apiData.totp;

    //Bello column are only required in case of 5 Paisa Broker
    delete apiData.appSource;
    delete apiData.appName;
    delete apiData.encKey;
    delete apiData.pin;
    // delete apiData.email;
    delete apiData.userId;
  } else if (rowData["Broker"] == "ANGELONE") {
    delete apiData.dob;
    //Bellow column are only required in case of 5 Paisa Broker
    delete apiData.appSource;
    delete apiData.appName;
    delete apiData.encKey;
    delete apiData.pin;
    // delete apiData.email;
    delete apiData.userId;
  } else if (rowData["Broker"] == "FPAISA") {
    apiData["user_key"] = apiData.apiKey;
    apiData["api_password"] = apiData.secretKey;
    apiData["enc_key"] = apiData.encKey;
    apiData["user_id"] = apiData.userId;
    apiData["app_name"] = apiData.appName;
    apiData["app_source"] = apiData.appSource;

    delete apiData.apiKey;
    delete apiData.secretKey;
    delete apiData.encKey;
    delete apiData.userId;
    delete apiData.appName;
    delete apiData.appSource;

    // delete apiData.email;
    delete apiData.dob;
    delete apiData.password;
  } else if (rowData["Broker"] == "SHAREKHAN") {
    delete apiData.appName;
    delete apiData.appSource;
    delete apiData.pin;
    delete apiData.encKey;
    // delete apiData.email;
    delete apiData.userId;
  } else if (rowData["Broker"] == "ICICI") {
    delete apiData.dob;
    delete apiData.appName;
    delete apiData.appSource;
    delete apiData.pin;
    delete apiData.encKey;
    delete apiData.userId;
  }
};

//validate client credentials columns
const validateClientCredsColumns = (inputColumns) => {
  const expectedColumns = [
    "Client ID",
    "ClientName",
    "Broker",
    "apiKey",
    "secretKey",
    "password",
    "dob",
    "totp",
    "appName",
    "appSource",
    "pin",
    "email",
    "encKey",
    "userId",
    "marketSecretKey",
    "marketApiKey",
    "isActiveWebSocket",
  ];
  //const expectedColumns = ["Client ID", "Broker", "apiKey", "secretKey","password","dob","totp"];
  var identical = true;
  var issues = [];
  if (inputColumns.length != expectedColumns.length) {
    return [false, "invalid sheet"];
  }
  expectedColumns.forEach((expectedColName, index) => {
    if (expectedColName !== inputColumns[index]) {
      identical = false;
      const issue = {};
      issue[inputColumns[index]] = expectedColName;
      issues.push(issue);
    }
  });

  return [identical, issues];
};

function formatDob(dob) {
  if (!dob || typeof dob === "string") return dob; // Return empty string if invalid input

  if (typeof dob !== "string") {
    dob = String(dob);
  }
  let cleanedDob = dob?.replace(/\D/g, ""); // Remove non-numeric characters

  // If length > 8, trim it; if length < 8, append digits from "123456789"
  if (cleanedDob.length < 8) {
    cleanedDob += "987654321".slice(0, 8 - cleanedDob.length);
  }

  return String(cleanedDob.slice(0, 8)).trim(); // Ensure final length is exactly 8 digits
}

const validateClientCredsRows = (rowDetails) => {
  var statusResult = {};

  const email = rowDetails["EMAIL"];
  const phone = rowDetails["PhNumber"];
  const clientID = rowDetails["Client ID"];
  const dob = rowDetails["DOB"];

  const validEmail = email
    ? /^\w+([\.-]?\w+)*@\w+([\.-]?\w+)*(\.\w{2,3})+$/.test(email)
    : true;
  const validPhone = phone ? /^\d{10}$/.test(phone) : true;
  const validClientID = clientID ? /^[a-zA-Z0-9_]*$/.test(clientID) : true;
  const validDob = dob ? /^\d{8}$/.test(dob) : true;

  if (validEmail && validPhone && validClientID && validDob) {
    statusResult["status"] = true;
    statusResult["data"] = {};
    return statusResult;
  } else {
    const data = {
      email: validEmail,
      phone: validPhone,
      clientID: validClientID,
      dob: validDob,
    };

    statusResult["status"] = false;
    statusResult["data"] = data;
    return statusResult;
  }
};

//transform sheet coloumns according to the api key and value pairs and data for table
//everything will be string except app_source
const form_table_api = (rowData, apiData, columnName, value) => {
  rowData[columnName] = value
    ? typeof value === "number"
      ? value.toString().trim()
      : typeof value === "boolean"
        ? value
        : value.trim()
    : value;
  const colName = columnName;
  if (colName !== "Broker") {
    switch (colName) {
      // case "email":
      //   apiData["email_id"] = String(value);
      //   break;
      case "Client ID":
        apiData["client_code"] = String(value).trim();
        break;
      case "phnumber":
        apiData["contact_number"] = String(value).trim();
        break;
      case "dob":
        apiData["dob"] = formatDob(value);
        // apiData["dob"] = value || value ==="x" ?  ? String(value).trim();
        break;
      default:
        apiData[colName] =
          colName == "app_source"
            ? Number(
              value
                ? typeof value === "number"
                  ? value.toString().trim()
                  : value.trim()
                : value
            )
            : typeof value === "boolean"
              ? value
              : String(value).trim();
    }
  }
};

//---------------------------------------------------------------------------------
//creating a function to write a excel sheet
function createExcelFile(columnHeaderType, clientCreds = { rows: [] }) {
  // Determine the column headers based on the parameter
  let headers;
  let excelData = [];
  if (columnHeaderType === "set1") {
    // headers = [
    //   "Client ID",
    //   "ClientName",
    //   "Broker",
    //   "apiKey",
    //   "secretKey",
    //   "password",
    //   "dob",
    //   "totp",
    //   "appName",
    //   "appSource",
    //   "pin",
    //   "email",
    //   "encKey",
    //   "userId",
    // ];
    headers = clientHeaderExcel;
    // headers = ["Client ID", "Broker", "apiKey", "secretKey"];
  } else if (columnHeaderType === "set2") {
    headers = ["ClientId", "Broker", "Capital Per Symbol"];
  } else if (columnHeaderType === "trade-with-excel") {
    headers = [
      "Client ID",
      "Orderside",
      "Order Type",
      "Product Type",
      "Exchange",
      "Symbol",
      "Quantity",
      "Price/Limit Price",
      "Sltrigger-price",
    ];
  } else if (columnHeaderType === "Offline") {
    headers = [
      "ClientId",
      "Broker",
      "Client Name",
      "Symbol",
      "BuyPrice",
      "Quantity",
    ];
  } else if (columnHeaderType === "uploaded_clients_set") {
    excelData = clientCreds?.map((item) => {
      const row = {};
      clientHeaderExcel.forEach((header) => {
        const headerItem = item[formattedFields[header]];
        row[header] =
          header === "IsActiveWebSocket" && !headerItem
            ? headerItem
            : headerItem || ""; // Add header value or empty string
      });
      return row;
    });
    console.log("excelData", excelData);

    headers = clientHeaderExcel;
  } else {
    console.error(
      'Invalid columnHeaderType. Supported values: "set1" or "set2".'
    );
    return;
  }

  // Create a worksheet
  let ws;
  if (columnHeaderType === "uploaded_clients_set") {
    ws = xlsx.utils.json_to_sheet(excelData, { header: headers });
  } else {
    const wsData = [headers];
    ws = xlsx.utils.aoa_to_sheet(wsData);
  }

  // Create a workbook and add the worksheet
  const wb = xlsx.utils.book_new();
  xlsx.utils.book_append_sheet(wb, ws, "Sheet1");

  const downloadsPath = path.join(os.homedir(), "Downloads");
  const timestamp = new Date().toISOString().replace(/:/g, "-");

  const fileName =
    columnHeaderType === "set1"
      ? "clientCredSample"
      : columnHeaderType === "Offline"
        ? "Offline_Clients_Holdings"
        : columnHeaderType === "uploaded_clients_set"
          ? "uploaded_clients"
          : columnHeaderType === "trade-with-excel" ? 'trade-with-excel' : "bulkOrderSample";

  const outputPath = path.join(downloadsPath, `${fileName}_${timestamp}.xlsx`);

  // Save the workbook to the specified path
  xlsx.writeFile(wb, outputPath);
}

//transforming excel sheet into the api body, rows and columns
// const convertSheetJson = (path) => {
//   let [range, worksheet] = getClientSheet(path);
//   var columns = [];
//   var rows = [];
//   var apiBody = {};

//   for (let row = range.s.r; row <= range.e.r; row++) {
//     //creating object for each row
//     let rowData = {},
//       apiData = {};
//     rowData.id = row + 1;

//     let cell = null;

//     for (let col = range.s.c; col <= range.e.c; col++) {
//       //reading cell from csv
//       cell = worksheet[xlsx.utils.encode_cell({ r: row, c: col })];
//       if (!cell || !cell.v) {
//         break;
//       }

//       //0th row is column names and remainng rows are data
//       // row == 0 ? columns.push(cell.v) : (rowData[columns[col]] = cell.v);
//       row == 0
//         ? columns.push(cell.v)
//         : form_table_api(rowData, apiData, columns[col], cell.v);
//     }

//     //break out of loop if row and column is not found
//     if (!cell || !cell.v) {
//       break;
//     }

//     if (row == 0) {
//       const [identical, issues] = validateClientCredsColumns(columns);

//       //no action is taking if the excel sheet is wrong
//       if (!identical) {
//         return [identical, {}];
//       }
//     }

//     //pushing data into the api body
//     if (row > 0) {
//       //validating the row data for email, phone , client Id and DOB
//       const rowStatus = validateClientCredsRows(rowData);
//       rowData["rowStatus"] = rowStatus;
//       rowData["loginStatus"] = false;
//       rowData["ltpStatus"] = false;
//       //create broker array is it's first time
//       const currentBroker = rowData["Broker"].toUpperCase();
//       if (!(currentBroker in apiBody)) {
//         apiBody[currentBroker] = [];
//       }
//       //sanitizing the apibody according to the broker
//       sanitizeApiBody(apiData, rowData);
//       //adding the data into the api body
//       apiBody[currentBroker].push(apiData);
//       rows.push(rowData);
//     }
//   }

//   //true if uploaded sheet is valid and identical
//   return [true, { columns: columns, rows: rows, apiBody: apiBody }];
// };

const convertSheetJson = (path) => {
  let [range, worksheet] = getClientSheet(path);
  var columns = [];
  var rows = [];
  var apiBody = {};

  for (let row = range.s.r; row <= range.e.r; row++) {
    let rowData = {},
      apiData = {};
    rowData.id = row + 1;

    let cell = null;

    // Skip row if the first cell is empty
    cell = worksheet[xlsx.utils.encode_cell({ r: row, c: range.s.c })];
    if (!cell || !cell.v) {
      continue;
    }

    for (let col = range.s.c; col <= range.e.c; col++) {
      cell = worksheet[xlsx.utils.encode_cell({ r: row, c: col })];
      if (!cell || !cell.v) {
        continue;
      }

      if (row === range.s.r) {
        columns.push(cell.v);
      } else {
        form_table_api(rowData, apiData, columns[col], cell.v);
      }
    }

    // Validate columns only for the first row
    if (row === range.s.r) {
      const [identical, issues] = validateClientCredsColumns(columns);

      if (!identical) {
        console.error("Column validation failed:", issues);
        // Continue processing to collect more potential issues
      }
    }

    if (row > range.s.r) {
      const rowStatus = validateClientCredsRows(rowData);

      if (rowData?.["isActiveWebSocket"]) {
        rowData["isActiveWebSocket"] = true;
      } else {
        rowData["isActiveWebSocket"] = false;
      }

      rowData["rowStatus"] = rowStatus;
      rowData["loginStatus"] = false;
      rowData["ltpStatus"] = false;

      const currentBroker = rowData["Broker"].toUpperCase();
      if (!(currentBroker in apiBody)) {
        apiBody[currentBroker] = [];
      }

      sanitizeApiBody(apiData, rowData);
      apiBody[currentBroker].push({
        ...apiData,
        isActiveWebSocket: apiData?.isActiveWebSocket || false,
      });
      rows.push(rowData);
    }
  }

  // True if uploaded sheet is valid and identical
  return [true, { columns: columns, rows: rows, apiBody: apiBody }];
};

//composite key logic

const updateClientCreds = (uploaded, existing) => {
  const apiBody = {};

  uploaded.rows.forEach((uploadedCl) => {
    const idx = existing.rows.findIndex(
      (existingCl) =>
        uploadedCl["Client ID"] == existingCl["Client ID"] &&
        uploadedCl["Broker"] == existingCl["Broker"]
    );

    if (idx !== -1) {
      //update the data
      existing.rows[idx] = uploadedCl;
    } else {
      //apped the data
      existing.rows.push(uploadedCl);
    }
  });

  //after appending new creds, into existing data. API body can be created from it
  existing.rows.forEach((rowData) => {
    const broker = rowData.Broker.toUpperCase();
    var apiData = null;
    if (broker === "MOSWAL") {
      apiData = {
        client_code: rowData["Client ID"],
        apiKey: rowData["apiKey"],
        password: rowData["password"],
        dob: String(rowData["dob"]),
        totp: rowData["totp"],
      };
    }
    // else if(broker === "FPAISA"){
    //   apiData = {
    //     client_code: rowData["Client ID"],
    //     app_source: rowData["aapSource"],
    //     app_name:rowData["aapName"],
    //     user_id:rowData["userId"],
    //     user_key: rowData["apiKey"],
    //     api_password:rowData["secretKey"],
    //     password:rowData["password"],
    //     totp:rowData["totp"],
    //     email: rowData["email"],
    //     dob:String(rowData["dob"]),
    //     enc_key:rowData["encKey"],
    //     pin:String(rowData["pin"])
    //   }
    // }
    else {
      apiData = {
        client_code: rowData["Client ID"],
        apiKey: rowData["apiKey"],
        secretKey: rowData["secretKey"],
      };
    }
    if (!(broker in apiBody)) {
      apiBody[broker] = [];
    }
    apiBody[broker].push(apiData);
  });
  existing.apiBody = apiBody;

  return existing;
};
//converting order details of each clients from excel to JSON
const convertClientOrdersJson = (path) => {
  var [range, worksheet] = getClientSheet(path);
  var columns = [];
  var clientOrderJSON = {};
  for (let row = range.s.r; row <= range.e.r; row++) {
    var rowData = {};
    for (let col = range.s.c; col <= range.e.c; col++) {
      let cell = worksheet[xlsx.utils.encode_cell({ r: row, c: col })];
      row == 0 ? columns.push(cell.v) : (rowData[columns[col]] = cell.v);
    }

    if (row > 0) {
      clientOrderJSON[rowData["ClientId"]] = rowData;
    }
  }

  return clientOrderJSON;
};

//function to setup client table in dashboard left sider
const clientsState = (clientStates) => {
  var stateTransform = [];
  var counter = 1;

  const keys = clientStates[0] ? Object.keys(clientStates[0]) : [];

  keys.forEach((broker) => {
    clientStates[0][broker].forEach((item) => {
      const clientId = Object.keys(item)[0];
      const status = item[clientId];
      var jsonObj = {
        id: counter,
        name: clientId,
        broker: broker,
        actions: status == "success",
        status: status,
        description: item?.description,
      };
      stateTransform.push(jsonObj);
      counter += 1;
    });
  });

  return stateTransform;
};

//for equity
const fillStockItem = (index, cell, stockItem) => {
  switch (index) {
    case 0:
      stockItem["Exch"] = cell;
      break;
    case 1:
      stockItem["ExchType"] = cell;
      break;
    case 2:
      stockItem["Scripcode"] = cell;
      break;
    case 3:
      stockItem["Name"] = cell;
      break;
    case 4:
      stockItem["Series"] = cell;
      break;
    case 5:
      stockItem["Expiry"] = cell;
      break;
    case 6:
      stockItem["CpType"] = cell;
      break;
    case 7:
      stockItem["StrikeRate"] = cell;
      break;
    case 9:
      stockItem["LotSize"] = cell;
      break;
    default:
  }
};

//fetches and store the list of symbols data from url and saves the data
const getStockSymbolsList = async (path) => {
  try {
    var symbolList = await axios.get(
      "http://content.indiainfoline.com/IIFLTT/Scripmaster.csv"
    );
    symbolList = symbolList.data;

    //
    if (fs.existsSync(path)) {
      // The file exists, so you can proceed with deleting it
      fs.unlinkSync(path, (err) => {
        if (err) {
          console.error(err);
          throw new Error("File deleteion error");
        }
      });
    }
    appendFileSync(path, symbolList);
    return "success";
  } catch (error) {
    return error;
  }
};
const readCsvSymbolList = async (path, store) => {
  let date = new Date();
  let currentdate =
    date.getDate() + "/" + date.getMonth() + "/" + date.getFullYear();
  //retrieving stored data of symbols
  const symbolDropdownData = retrieveStore.readMemory(store, "symbolDropdown");

  if (
    symbolDropdownData &&
    fs.existsSync(path) &&
    symbolDropdownData.lastTimeStamp === currentdate
  ) {
    return;
  }
  const res = await getStockSymbolsList(path);
  if (res !== "success") {
    store.set("symbolDropdown", {
      NSE: [],
      BSE: [],
      lastTimeStamp: "error : " + res + " " + currentdate, //currentdate,
    });
    return;
  }
  //reading data from the downloaded excel sheet of symbols list
  let [range, worksheet] = getClientSheet(path);
  let NSEList = []; //NSE equity list
  let BSEList = []; //BSE equity list
  let OptionsList = [];
  let FuturesList = [];
  let StrikeRate = [];
  let StrikeRateDropDown = [];
  let expiry = [];
  let ExpiryDropdown = [];
  let optionIndexes = [
    "NIFTY",
    "FINNIFTY",
    "BANKNIFTY",
    "MIDCPNIFTY",
    "NIFTYNXT50",
    "SENSEX",
    "BANKEX",
    "SENSEX50",
  ];
  let optionIndexesDropdown = [
    { label: "NIFTY", value: "NIFTY" },
    { label: "FINNIFTY", value: "FINNIFTY" },
    { label: "BANKNIFTY", value: "BANKNIFTY" },
    { label: "MIDCPNIFTY", value: "MIDCPNIFTY" },
    { label: "SENSEX", value: "SENSEX" },
    { label: "BANKEX", value: "BANKEX" },
    { label: "SENSEX50", value: "SENSEX50" },
  ];
  let optionsSymbols = [];
  let optionSymbolsDropdown = [];
  let symbolDict = {};
  // Optimized parsing using 2D array
  const data = xlsx.utils.sheet_to_json(worksheet, { header: 1 });
  
  for (let i = 1; i < data.length; i++) {
    const row = data[i];
    if (!row || row.length === 0) continue;
    
    const stockItem = {
      Exch: row[0],
      ExchType: row[1],
      Scripcode: row[2],
      Name: row[3],
      Series: row[4],
      Expiry: row[5],
      CpType: row[6],
      StrikeRate: row[7],
      LotSize: row[9]
    };

    //filtering for equity
    if (stockItem["Series"] == "EQ") {
      let dropdownItem = {
        Scripcode: stockItem["Scripcode"],
        label: stockItem["Name"],
        value: stockItem["Name"],
        LotSize: stockItem["LotSize"],
        ExchType: "CASH",
        symbolName: String(stockItem["Name"] || "").split(" ")[0],
        Exch: stockItem["Exch"],
      };
      if (stockItem["Exch"] == "N") {
        NSEList.push(dropdownItem);
      }
      if (stockItem["Exch"] == "B") {
        BSEList.push(dropdownItem);
      }
      symbolDict[dropdownItem["Scripcode"]] = dropdownItem;
    }

    //filtering for derivatives and MCX
    if (
      stockItem["ExchType"] === "D" ||
      stockItem["Exch"] === "M" ||
      stockItem["ExchType"] === "U"
    ) {
      let exp = "-";
      let symbSlice = "";
      if (stockItem["Expiry"] && stockItem["Expiry"] !== 0) {
        exp = outerHelpers.formatOptionDate(String(stockItem["Expiry"]));
      }
      if (stockItem["Name"]) {
        symbSlice = String(stockItem["Name"]).split(" ")[0];
      }

      let dropDownItem_derivatives = {
        Scripcode: stockItem["Scripcode"],
        Exch:
          stockItem["Exch"] == "N"
            ? "NSE"
            : stockItem["Exch"] == "B"
              ? "BSE"
              : "MCX",
        label: stockItem["Name"],
        value: stockItem["Name"],
        LotSize: stockItem["LotSize"],
        Expiry: exp,
        StrikeRate: stockItem["StrikeRate"],
        symbolName: symbSlice,
        ExchType: "DERIVATIVES",
      };

      //options
      if (stockItem["CpType"] === "CE" || stockItem["CpType"] === "PE") {
        OptionsList.push(dropDownItem_derivatives);
        if (!StrikeRate.includes(stockItem["StrikeRate"])) {
          StrikeRate.push(stockItem["StrikeRate"]);
          StrikeRateDropDown.push({
            label: stockItem["StrikeRate"],
            value: stockItem["StrikeRate"],
          });
        }
        if (!expiry.includes(stockItem["Expiry"])) {
          expiry.push(stockItem["Expiry"]);
          ExpiryDropdown.push({ label: exp, value: exp });
        }

        if (
          !optionsSymbols.includes(symbSlice) &&
          !optionIndexes.includes(symbSlice)
        ) {
          optionsSymbols.push(symbSlice);
          optionSymbolsDropdown.push({ label: symbSlice, value: symbSlice });
        }
      }

      //futures
      if (stockItem["CpType"] === "XX") {
        FuturesList.push(dropDownItem_derivatives);
      }
    }
  }

  store.set("symbolDropdown", {
    NSE: NSEList,
    BSE: BSEList,
    symbolDictionary: symbolDict,
    OptionsList: OptionsList,
    FuturesList: FuturesList,
    StrikeRateDropDown: StrikeRateDropDown,
    ExpiryDropdown: ExpiryDropdown,
    optionIndexesDropdown: optionIndexesDropdown,
    optionSymbolsDropdown: optionSymbolsDropdown,
    lastTimeStamp: currentdate,
  });
};

const parseUiRowsToCliCreds = (rows) => {
  const cliCreds = [];
  rows.forEach((credItem) => {
    cliCreds.push({
      client_code: credItem["Client ID"],
      Broker: credItem["Broker"],
      apiKey: credItem["apiKey"],
      secretKey: credItem["secretKey"],
    });
  });
  return cliCreds;
};
//saving sheet to cli exe directory
const saveCliExeSheet = (saveCsvPath, rows) => {
  let outputFileName = path.resolve(saveCsvPath, "creds_merged.xlsx");
  const workbook = xlsx.utils.book_new();
  const worksheet = xlsx.utils.json_to_sheet(parseUiRowsToCliCreds(rows));
  // Add the worksheet to the workbook
  xlsx.utils.book_append_sheet(workbook, worksheet, "Sheet1");

  // Write the workbook to a file
  xlsx.writeFile(workbook, outputFileName);
};

export {
  createExcelFile,
  convertSheetJson,
  clientsState,
  convertClientOrdersJson,
  updateClientCreds,
  readCsvSymbolList,
  saveCliExeSheet,
  orderClientIDs,
};
