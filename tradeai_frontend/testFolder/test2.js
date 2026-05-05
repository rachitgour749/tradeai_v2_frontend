let bids = [
    { Size: 100, Price: 27.55, TotalOrders: 1, BuyBackMarketMaker: 0 },
    { Size: 150, Price: 27.5, TotalOrders: 1, BuyBackMarketMaker: 0 },
    { Size: 50, Price: 27.45, TotalOrders: 1, BuyBackMarketMaker: 0 },
    { Size: 150, Price: 27.4, TotalOrders: 1, BuyBackMarketMaker: 0 },
    { Size: 50, Price: 27.15, TotalOrders: 1, BuyBackMarketMaker: 0 }
  ]
  let asks = [
    { Size: 150, Price: 29.25, TotalOrders: 1, BuyBackMarketMaker: 0 },
    { Size: 950, Price: 29.3, TotalOrders: 2, BuyBackMarketMaker: 0 },
    { Size: 150, Price: 29.4, TotalOrders: 1, BuyBackMarketMaker: 0 },
    { Size: 100, Price: 29.5, TotalOrders: 1, BuyBackMarketMaker: 0 },
    { Size: 100, Price: 29.95, TotalOrders: 2, BuyBackMarketMaker: 0 }
  ]
  
  let arrBidsAsks = []
  
  bids.forEach((bid,idx)=>{
      arrBidsAsks.push({
        sno:idx+1,
        BidRate: bid.Price,
        BidQty: bid.TotalOrders,
      })
  })
  
  asks.forEach((ask,idx)=>{
    arrBidsAsks[idx]['AskQty'] = ask.TotalOrders
    arrBidsAsks[idx]['AskRate'] = ask.Price
  })
