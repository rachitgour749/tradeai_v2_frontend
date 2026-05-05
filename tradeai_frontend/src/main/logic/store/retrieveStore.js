import { handlerPlaceScripBook } from "../../logic/clientAPI";
const readMemory = (store, field) => {
  switch (field) {
    case "All":
      return {
        watchlist: readWatchlist(store),
        clientCredentials: readClientCreds(store),
        group: readGroups(store),
        symbolDropdown: readDropdownSymbols(store),
        clientStatus: readClientStatus(store),
        electronDir: readElectronDirectory(store),
        envType: readEnvType(store),
        lastLiveDataProps: readLastBrokerLiveData(store)
      };
    case "clientCreds":
      return readClientCreds(store);
    case "watchlist":
      return readWatchlist(store);
    case "group":
      return readGroups(store);
    case "clientStatus":
      return readClientStatus(store);

    case "symbolDropdown":
      return readDropdownSymbols(store);
    case "activeWebsocketBroker":
      return readActiveWebsocketBroker(store);
  }
};

const readWatchlist = (store) => {
  if (store.has("watchlist")) {
    const watchlistData = store.get("watchlist");
    return watchlistData;
  } else {
    return null;
  }
};

const readClientCreds = (store) => {
  if (store.has("clientCreds")) {
    const clientCredentials = store.get("clientCreds");
    return clientCredentials;
  } else {
    return null;
  }
};

const readGroups = (store) => {
  if (store.has("group")) {
    const groups = store.get("group");
    return groups;
  } else {
    return null;
  }
};

const readClientStatus = (store) => {
  if (store.has("clientStatus")) {
    const clientStatus = store.get("clientStatus");
    return clientStatus;
  } else {
    return null;
  }
};

const readDropdownSymbols = (store) => {
  if (store.has("symbolDropdown")) {
    const symbolDropdown = store.get("symbolDropdown");
    return symbolDropdown;
  } else {
    return null;
  }
};

const readElectronDirectory = (store) => {
  if (store.has("electronDir")) {
    const electronDir = store.get("electronDir");
    return electronDir;
  } else {
    return null;
  }
};

const readEnvType = (store) => {
  if (store.has("environment")) {
    const electronDir = store.get("environment");
    return electronDir;
  } else {
    return null;
  }
};

const readLastBrokerLiveData = (store) => {
  if (store.has("liveData")) {
    const electronDir = store.get("liveData");
    return electronDir;
  } else {
    return null;
  }
};

const readActiveWebsocketBroker = (store) => {
  if (store.has("activeWebsocketBroker")) {
    const activeWebsocketBrokerData = store.get("activeWebsocketBroker");
    return activeWebsocketBrokerData;
  } else {
    return null;
  }
};
export { readMemory };
