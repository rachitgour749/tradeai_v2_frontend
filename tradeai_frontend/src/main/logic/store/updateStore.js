const updateMemory = (store, field, subField, data) => {
  switch (field) {
    case "watchlist":
      updateWatchlist(store, subField, data);
      break;
    case "group":
      updateGroup(store, subField, data);
      break;
    case "clientCreds":
      updateClientCreds(store, subField, data);
      break;
    case "clientStatus":
      updateClientStatus(store, subField, data);
      break;
    case "activeWebsocketBroker":
      updateActiveWebsocketBroker(store, subField, data);
      break;
  }
};

const updateWatchlist = (store, subField, data) => {
  if (subField == "All") {
    store.set("watchlist", data);
  }
};

const updateGroup = (store, subField, data) => {
  if (subField == "All") {
    store.set("group", data);
  }
};

const updateClientCreds = (store, subField, data) => {
  if (subField == "All") {
    store.set("clientCreds", data);
  }
};

const updateClientStatus = (store, subField, data) => {
  if (subField == "All") {
    store.set("clientStatus", data);
  }
};
const updateActiveWebsocketBroker = (store, subField, data) => {
  if (subField == "All") {
    store.set("activeWebsocketBroker", data);
  }
};

export { updateMemory };
