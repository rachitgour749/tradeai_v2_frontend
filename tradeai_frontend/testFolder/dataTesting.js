var marketData = {
    MessageCode: 1502,
    MessageVersion: 4,
    ApplicationType: 0,
    TokenID: 0,
    ExchangeSegment: 1,
    ExchangeInstrumentID: 11536,
    ExchangeTimeStamp: 1385890437,
    Bids: [
      { Size: 27, Price: 3497.45, TotalOrders: 1, BuyBackMarketMaker: 0 },
      { Size: 75, Price: 3497.1, TotalOrders: 1, BuyBackMarketMaker: 0 },
      { Size: 36, Price: 3497, TotalOrders: 2, BuyBackMarketMaker: 0 },
      { Size: 143, Price: 3496.7, TotalOrders: 2, BuyBackMarketMaker: 0 },
      { Size: 18, Price: 3496.65, TotalOrders: 1, BuyBackMarketMaker: 0 }
    ],
    Asks: [
      { Size: 9, Price: 3497.95, TotalOrders: 1, BuyBackMarketMaker: 0 },
      { Size: 32, Price: 3498, TotalOrders: 4, BuyBackMarketMaker: 0 },
      { Size: 5, Price: 3498.2, TotalOrders: 1, BuyBackMarketMaker: 0 },
      { Size: 3, Price: 3498.5, TotalOrders: 1, BuyBackMarketMaker: 0 },
      { Size: 41, Price: 3498.55, TotalOrders: 2, BuyBackMarketMaker: 0 }
    ],
    Touchline: {
      BidInfo: { Size: 27, Price: 3497.45, TotalOrders: 1, BuyBackMarketMaker: 0 },
      AskInfo: { Size: 9, Price: 3497.95, TotalOrders: 1, BuyBackMarketMaker: 0 },
      LastTradedPrice: 3497.45,
      LastTradedQunatity: 2,
      TotalBuyQuantity: 76270,
      TotalSellQuantity: 111300,
      TotalTradedQuantity: 123809,
      AverageTradedPrice: 3498.68,
      LastTradedTime: "2023-12-01T04:03:56.000Z",
      LastUpdateTime: "2023-12-01T04:03:57.000Z",
      PercentChange: 0.2824291776579946,
      Open: 3500,
      High: 3506.4,
      Low: 3490.05,
      Close: 3487.6,
      TotalValueTraded: null,
      BuyBackTotalBuy: 0,
      BuyBackTotalSell: 0
    },
    BookType: 1,
    XMarketType: 1,
    SequenceNumber: 1236746465608270
  }

  const getData = ()=>{
    let instrumentId = marketData.ExchangeInstrumentID
    let ltp = marketData.Touchline.LastTradedPrice
   
  }

  getData()