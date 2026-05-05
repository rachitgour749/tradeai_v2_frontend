const axios = require("axios");
const baseUrlYahooFin = "https://query1.finance.yahoo.com/v8/finance/chart";
const getSymbolName = (symb) => {
  switch (symb) {
    case "NIFTY":
      return `%5ENSEI`;
    case "BANKNIFTY":
      return `^NSEBANK`;
    // case "FINNIFTY":
    //   return `^FINNIFTY`;
    // case "MIDCPNIFTY":
    //   return `^NSEMDCP50`;
    case "SENSEX":
      return `^BSESN`;
    case "CRUDEOIL":
      return `CL=F`;
    case "GOLD":
      return `GC=F`;
    case "SILVER":
      return `SI=F`;
    default:
      return false;
  }
};
const previousClosingPrice = async (msg) => {
  var symbolData = {
    NIFTY: { Price: 0, Prev_Close: 0 },
    BANKNIFTY: { Price: 0, Prev_Close: 0 },
    FINNIFTY: { Price: 0, Prev_Close: 0 },
    MIDCPNIFTY: { Price: 0, Prev_Close: 0 },
    SENSEX: { Price: 0, Prev_Close: 0 },
    CRUDEOIL: { Price: 0, Prev_Close: 0 },
    GOLD: { Price: 0, Prev_Close: 0 },
    SILVER: { Price: 0, Prev_Close: 0 },
  };

  try {
    const data = await getCurrentMarketData("INR=x");
    const ltpINR = data.regularMarketPrice;
    //This block is used to get LTP and LDP prices of Indexes
    for (let i = 0; i < msg.length; i++) {
      const endPoint = getSymbolName(msg[i]);
      if (endPoint) {
        try {
          const response = await axios.get(`${baseUrlYahooFin}/${endPoint}`);
          if (response.status === 200) {
            // Parse the response data
            const data = response.data;
            // Extract the last closing price
            let closingPrice = data.chart.result[0].meta.previousClose;
            let currentPrice = data.chart.result[0].meta.regularMarketPrice;

            if (msg[i] == "CRUDEOIL") {
              closingPrice = (closingPrice * ltpINR).toFixed(2);
              currentPrice = (currentPrice * ltpINR).toFixed(2);
            }
            if (msg[i] == "SILVER") {
              let oneGramPriceAtClose = convertOunceGramPrice(closingPrice);
              let oneGramPriceAtCurrent = convertOunceGramPrice(currentPrice);
              closingPrice = (oneGramPriceAtClose * 1000 * ltpINR).toFixed(2); //1kg gram of gold price in INR previous day
              currentPrice = (oneGramPriceAtCurrent * 1000 * ltpINR).toFixed(2); //1kg gram of gold price in INR now
            }
            if (msg[i] == "GOLD") {
              let oneGramPriceAtClose = convertOunceGramPrice(closingPrice);
              let oneGramPriceAtCurrent = convertOunceGramPrice(currentPrice);
              closingPrice = (oneGramPriceAtClose * 10 * ltpINR).toFixed(2); //10 gram of gold price in INR previous day
              currentPrice = (oneGramPriceAtCurrent * 10 * ltpINR).toFixed(2); //10 gram of gold price in INR now
            }
            symbolData[msg[i]] = {
              Price: currentPrice,
              Prev_Close: closingPrice,
            };
          }
        } catch (e) {
          console.log("Error In Yahoo", e);
        }
      }
    }
    console.log("Yahoo Fin Data : ", symbolData);
    process.send({ type: "other", data: symbolData });
  } catch (error) {
    console.error("An error occurred:", error);
  }
};

const convertOunceGramPrice = (ouncePrice) => {
  const gramsPerOunce = 31.1;
  return (ouncePrice / gramsPerOunce).toFixed(2); // Returns price per gram with 2 decimal places
};

const getCurrentMarketData = async (param) => {
  //This line of code is used to get INR price
  const inrResData = await axios.get(`${baseUrlYahooFin}/${param}`);
  let inrPrice =
    inrResData.status === 200 ? inrResData.data.chart.result[0].meta : 0;
  return inrPrice;
};

const getMarketData = async (param) => {
  let data = await getCurrentMarketData(param);
  process.send({ type: "symbol", data: data });
};
process.on("message", async (msg) => {
  // Call the function to get the closing price
  if (msg.type === "other") await previousClosingPrice(msg.payload);
  else if (msg.type === "symbol") getMarketData(msg.payload);
});
