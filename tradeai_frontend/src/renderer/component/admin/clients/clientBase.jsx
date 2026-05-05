import electron from "electron";
import React, { ChangeEvent, useEffect, useRef, useState } from "react";
import { useGlobalContext } from "../../../context/GlobalContext";
const ipcRenderer = electron.ipcRenderer || false;
import Store from "electron-store";
const store = new Store();
import SubmitModal from "./submitModal";
import ConnectModal from "../loader/connect-modal";
import ClientCredsTable from "./clientCredsTable";
import AddClientModal from "./AddClientModal";
import { toast } from "react-toastify";

import OfflineClientTable from "./OfflineClientTable";
import ModalBulkHolding from "./ModalBulkHolding";
import {
  MutlipleDeleteHoldingHandler,
  GetOfflineClient,
  clientBrokerConnection,
  deleteAllOnlineClients,
  deleteSingleClient,
  uploadClients,
  deleteClientsbyId,
  deleteAllClients,
  reconnectAllClients, //
} from "@services/transactions/transactions.service";
import AddSingleOfflineClient from "./AddSingleOfflineClient";
import { LoginStatus, warnMessage } from "../../../constant/constant";
import { clientsState } from "../../../helpers";
import FullPageLoader from "../../common/FullPageLoader";
import CommonConfirmationModal from "../../common/CommonConfirmationModal";
import { Delete, Download, File, FileDown, FileUp, Trash2, UserPlus, Webhook, WifiSync } from "lucide-react";

const ClientBase = () => {
  const {
    clientCreds,
    setClientCreds,
    loginData,
    logginClients,
    setUser,
    setIsLiveDataConnected,
    selectedClientLtp,
    user,
    deleteCheckboxClients,
    setDeleteCheckboxClients,
    offlineRowData,
    setOfflineRowData,
    setOfflinebroker,
    setClientsData,
    setGroup_Clients,
    group_Clients,
    exchangeLiveDataHandler,
    setLiveDataModal,
    clientApiBodyFormatHandler,
  } = useGlobalContext();
  const [visible, setVisible] = useState(false);
  const [file, setFile] = useState({});
  const [submitVisible, setSubmitVisible] = useState(false);
  const [connectVisible, setConnectVisible] = useState(false);
  const [validSheet, setValidSheet] = useState(true);
  const [resStatus, setResStatus] = useState(true);
  const [loadError, setLoadError] = useState(false);
  const [loading, setLoading] = useState(false);
  const handler = () => setSubmitVisible(true);

  const [isFiltering, setIsFiltering] = useState(false);

  const [switch_GpCl, setswitch_GpCl] = useState("Online");
  const [fileOffline, setfileOffline] = useState(null);
  const [BulkHolding, setBulkHolding] = useState(false);
  const [BulkMOdalScreen, setBulkMOdalScreen] = useState("");
  const [SignleOfflineClient, setSignleOfflineClient] = useState(false);
  const [activeWebSocketBroker, setActiveWebSocketBroker] = useState({});
  const [isReadyToWebSocketConnection, setIsReadyToWebSocketConnection] =
    useState(false);
  const [rowData, setRowData] = useState(null);
  const [isOpen, setIsOpen] = useState(false);

  useEffect(() => {
    if (group_Clients?.length === 0 && store.get("clientCreds")) {
      const clientsArr = groupClientsInit(store.get("clientCreds")?.rows);
      const groupData = { default: clientsArr };
      setGroup_Clients(groupData);
    }
  }, []);

  const updateGroupClientsDeletionHandler = async (clientCredsIds) => {
    if (clientCredsIds.length) {
      const groupData = await ipcRenderer.invoke("readMemory-ipc", "group");

      Object.keys(groupData).forEach((key) => {
        groupData[key] = groupData[key].filter(
          (item) => !clientCredsIds.includes(item)
        );
      });

      const ipcReqBody = {
        field: "group",
        subField: "All",
        data: groupData,
      };
      setGroup_Clients(groupData);
      var memoryResult = await ipcRenderer.invoke(
        "updateMemory-ipc",
        ipcReqBody
      );
    }
  };

  useEffect(() => {
    setDeleteCheckboxClients((prev) =>
      switch_GpCl === "Offline" ? [] : [...prev]
    );
    return () => {
      setDeleteCheckboxClients([]);
    };
  }, [switch_GpCl]);

  //loggin all the clients
  const uploadLoginAllClients = async (reconnectResponse) => {
    try {
      // const reconnectResponse = await reconnectAllClients();
      if (reconnectResponse && Array.isArray(reconnectResponse?.rows)) {
        //adding dealerID
        reconnectResponse.apiBody["DEALERID"] = loginData["user_id"];

        setClientCreds(reconnectResponse.rows || []);

        const { DEALERID, ...rest } = reconnectResponse.apiBody;

        const updatedApiBody = clientApiBodyFormatHandler(rest);

        let apiStatus;
        try {
          const res = await clientBrokerConnection({
            DEALERID,
            ...updatedApiBody,
          });
          console.log("res", res);
          apiStatus = clientsState(res?.data);

          //calling clients login api for all brokers present in the excel sheet
          if (apiStatus?.length) {
            await ipcRenderer.invoke("set-clientStatusApiRes", {
              apiStatus: apiStatus,
            });
          }
        } catch (error) {
          console.log("error broker client", error);
        }
        setUser(apiStatus);
        //it will make loggin status to green from red in "Login Status" and "broker health" column
        logginClients.current = true;
        // const storeClientCredRows = result.rows;
        // let santisedArrayWithStatus = [];
        // const failed = [];
        // storeClientCredRows?.forEach((item) => {
        //   if (Array.isArray(apiStatus)) {
        //     const filteredObject = apiStatus?.filter((obj) => {
        //       return (
        //         obj.name === String(item["Client ID"]) && obj.broker === item.Broker
        //       );
        //     });
        //     //adding column for login status in the table (client credentials)
        //     santisedArrayWithStatus.push({
        //       ...item,
        //       loginStatus:
        //         filteredObject[0]?.status === "success"
        //           ? LoginStatus.LOGGED_IN
        //           : LoginStatus.LOGGED_OUT,
        //       description: filteredObject[0]?.description,
        //     });
        //     if (filteredObject[0]?.status !== "success")
        //       failed.push(item["Client ID"]);
        //   } else {
        //     failed.push(item["Client ID"]);
        //   }
        // });
        // if (failed.length)
        //   toast.error(`${failed.join()} Login failed, Please try again!`);

        // result["rows"] = santisedArrayWithStatus;
        // var memoryResult = await ipcRenderer.invoke("updateMemory-ipc", {
        //   field: "clientCreds",
        //   subField: "All",
        //   data: result,
        // });
        //loader while fetching response on loading the clients
        setResStatus(false);
        //logging status for cliets and brokers if logged in or not for the firs time
        if (apiStatus == "error") setLoadError(true);
        //state variables for displaying table of client credentials
        // setClientCredsCols(colnKeys);
        // setClientCreds(santisedArrayWithStatus);
        /// --- old way --- ///
        // let activeWebSocketFound = false;
        // for (let item of reconnectResponse?.rows) {
        //   if (item.isActiveWebSocket) {
        //     activeWebSocketFound = true;
        //     setActiveWebSocketBroker(item);
        //     setIsReadyToWebSocketConnection(true);
        //     break;
        //   }
        // }
        // if (!activeWebSocketFound) {
        //   for (let item of reconnectResponse?.rows) {
        //     if (
        //       ["MOSWAL", "IIFL"].includes(item.Broker) &&
        //       item["loginStatus"] === LoginStatus.LOGGED_IN
        //     ) {
        //       setActiveWebSocketBroker(item);
        //       setIsReadyToWebSocketConnection(true);
        //       break;
        //     }
        //   }
        // }

        /// --- new way --- ///

        const rows = reconnectResponse?.rows || [];

        const primary = rows.find((item) => item.isActiveWebSocket);
        const fallback = rows.find(
          (item) =>
            ["MOSWAL"].includes(item.Broker) &&
            item.loginStatus === LoginStatus.LOGGED_IN
        );

        const activeBroker = primary || fallback;

        if (activeBroker) {
          setActiveWebSocketBroker(activeBroker);
          setIsReadyToWebSocketConnection(true);
        }
      }
    } catch (error) {
      console.log("error of reconnect client", error);
    }
  };

  const loginAllClients = async () => {
    try {
      const reconnectResponse = await reconnectAllClients();
      if (reconnectResponse && Array.isArray(reconnectResponse?.rows)) {
        //adding dealerID
        reconnectResponse.apiBody["DEALERID"] = loginData["user_id"];

        setClientCreds(reconnectResponse.rows || []);

        const { DEALERID, ...rest } = reconnectResponse.apiBody;

        const updatedApiBody = clientApiBodyFormatHandler(rest);

        let apiStatus;
        try {
          const res = await clientBrokerConnection({
            DEALERID,
            ...updatedApiBody,
          });
          apiStatus = clientsState(res?.data);

          //calling clients login api for all brokers present in the excel sheet
          if (apiStatus?.length) {
            await ipcRenderer.invoke("set-clientStatusApiRes", {
              apiStatus: apiStatus,
            });
          }
        } catch (error) {
          console.log("error broker client", error);
        }
        setUser(apiStatus);
        //it will make loggin status to green from red in "Login Status" and "broker health" column
        logginClients.current = true;
        // const storeClientCredRows = result.rows;
        // let santisedArrayWithStatus = [];
        // const failed = [];
        // storeClientCredRows?.forEach((item) => {
        //   if (Array.isArray(apiStatus)) {
        //     const filteredObject = apiStatus?.filter((obj) => {
        //       return (
        //         obj.name === String(item["Client ID"]) && obj.broker === item.Broker
        //       );
        //     });
        //     //adding column for login status in the table (client credentials)
        //     santisedArrayWithStatus.push({
        //       ...item,
        //       loginStatus:
        //         filteredObject[0]?.status === "success"
        //           ? LoginStatus.LOGGED_IN
        //           : LoginStatus.LOGGED_OUT,
        //       description: filteredObject[0]?.description,
        //     });
        //     if (filteredObject[0]?.status !== "success")
        //       failed.push(item["Client ID"]);
        //   } else {
        //     failed.push(item["Client ID"]);
        //   }
        // });
        // if (failed.length)
        //   toast.error(`${failed.join()} Login failed, Please try again!`);

        // result["rows"] = santisedArrayWithStatus;
        // var memoryResult = await ipcRenderer.invoke("updateMemory-ipc", {
        //   field: "clientCreds",
        //   subField: "All",
        //   data: result,
        // });
        //loader while fetching response on loading the clients
        setResStatus(false);
        //logging status for cliets and brokers if logged in or not for the firs time
        if (apiStatus == "error") setLoadError(true);
        //state variables for displaying table of client credentials
        // setClientCredsCols(colnKeys);
        // setClientCreds(santisedArrayWithStatus);
        /// --- old way --- ///
        // let activeWebSocketFound = false;
        // for (let item of reconnectResponse?.rows) {
        //   if (item.isActiveWebSocket) {
        //     activeWebSocketFound = true;
        //     setActiveWebSocketBroker(item);
        //     setIsReadyToWebSocketConnection(true);
        //     break;
        //   }
        // }
        // if (!activeWebSocketFound) {
        //   for (let item of reconnectResponse?.rows) {
        //     if (
        //       ["MOSWAL", "IIFL"].includes(item.Broker) &&
        //       item["loginStatus"] === LoginStatus.LOGGED_IN
        //     ) {
        //       setActiveWebSocketBroker(item);
        //       setIsReadyToWebSocketConnection(true);
        //       break;
        //     }
        //   }
        // }

        /// --- new way --- ///

        const rows = reconnectResponse?.rows || [];

        const primary = rows.find((item) => item.isActiveWebSocket);
        const fallback = rows.find(
          (item) =>
            ["MOSWAL"].includes(item.Broker) &&
            item.loginStatus === LoginStatus.LOGGED_IN
        );

        const activeBroker = primary || fallback;

        if (activeBroker) {
          setActiveWebSocketBroker(activeBroker);
          setIsReadyToWebSocketConnection(true);
        }
      }
    } catch (error) {
      console.log("error of reconnect client", error);
    }
  };

  const handleFileChange = (e) => {
    if (loginData && clientCreds.length >= loginData?.allowed_clients) {
      toast.warn(warnMessage.client_limit);
      return;
    }

    if (e.target.files[0]) {
      setFile(e.target.files[0]);

      handler();
    }
  };

  const groupClientsInit = (clientRows) => {
    const clients = [];
    clientRows.forEach((item) => {
      clients.push(item["Client ID"]);
    });
    return clients;
  };

  // const uploadedClientsCSVHandler = async () => {
  //   if (!file || file.path == null || file.path == undefined) {
  //     return;
  //   }
  //   setConnectVisible(true);

  //   const formData = new FormData();
  //   formData.append("file", file);
  //   formData.append("allowed_clients", loginData?.allowed_clients);
  //   formData.append("availed_clients", clientCreds.length);

  //   try {
  //     const uploadedResponse = await uploadClients(formData);
  //     console.log("uploadedResponse", uploadedResponse);
  //     if (uploadedResponse && Array.isArray(uploadedResponse.rows)) {
  //       toast.success(uploadedResponse.message);
  //       setClientCreds(uploadedResponse.rows);
  //     }
  //   } catch (error) {
  //     console.log("error in upload clients", error);
  //   } finally {
  //     setConnectVisible(false);
  //   }
  // };

  const uploadedClientsCSVHandler = async () => {
    if (!file || file.path == null || file.path == undefined) {
      return;
    }
    setConnectVisible(true);

    var ipcReqBody = {
      filename: file.name,
      filePath: file.path,
      allowed_clients: loginData?.allowed_clients,
    };

    // //ipc to convert
    // var [validUpload, result, isAllowedWarn = false] = await ipcRenderer.invoke(
    //   "parse-clientcreds-ipc",
    //   ipcReqBody
    // );

    // if (isAllowedWarn) {
    //   setResStatus(false);
    //   setConnectVisible(false);
    //   toast.warn(warnMessage.client_limit);
    //   return;
    // }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("allowed_clients", loginData?.allowed_clients);
    formData.append("availed_clients", clientCreds.length);
    formData.append("dealer_id", loginData.user_id);
    let clientUploadedResponse = {
      rows: [],
      columns: [],
      apiBody: {},
    };
    try {
      const uploadedResponse = await uploadClients(formData);
      if (uploadedResponse && Array.isArray(uploadedResponse.rows)) {
        clientUploadedResponse = {
          rows: uploadedResponse?.rows,
          columns: uploadedResponse?.columns,
          apiBody: { ...uploadedResponse?.apiBody },
        };
        toast.success(uploadedResponse?.message);
        setClientCreds(uploadedResponse.rows);
      } else {
        toast.error(uploadedResponse.message);
      }
    } catch (error) {
      console.log("error in upload clients", error);
    }

    //saving xlsx into cli exe path
    // ipcReqBody = {
    //   rows: clientUploadedResponse?.rows,
    // };
    // const resSheet = await ipcRenderer.invoke("ipc-saveSheetToCliDir",ipcReqBody); //to create a csv for cmd
    // initializing default groups after uploading client creds
    const clientsArr = groupClientsInit(clientUploadedResponse?.rows);

    const existedGroupData = await ipcRenderer.invoke(
      "readMemory-ipc",
      "group"
    );

    const groupData = { ...existedGroupData, default: clientsArr };
    setValidSheet(true);
    ipcReqBody = {
      field: "group",
      subField: "All",
      data: groupData,
    };
    setGroup_Clients(groupData);
    var memoryResult = await ipcRenderer.invoke("updateMemory-ipc", ipcReqBody);

    //adding uid
    // const colnKeys = result["columns"].map((item, index) => {
    //   return {
    //     name: item,
    //     uid: item,
    //   };
    // });
    // await handleDeleteAll();

    const clientsDetails = clientUploadedResponse?.rows.map((item) => ({
      clientId: item["Client ID"] || "",
      clientName: item.ClientName || "",
      email: item.email || "",
      userId: item.userId || "",
    }));

    setClientsData(clientsDetails);

    await uploadLoginAllClients(clientUploadedResponse);
  };

  const setDeletedUpdatedClientStatus = async (clientId, broker, data) => {
    var clientStatus = await ipcRenderer.invoke(
      "readMemory-ipc",
      "clientStatus"
    );

    clientStatus = clientStatus?.filter(
      (clientData) =>
        clientData["name"] !== clientId || clientData["broker"] !== broker
    );
    setUser(clientStatus);

    var ipcReqBody = {
      field: "clientStatus",
      subField: "All",
      data: clientStatus,
    };
    var result = await ipcRenderer.invoke("updateMemory-ipc", ipcReqBody);

    const clientsDetails =
      result?.rows?.map((item) => ({
        clientId: item["Client ID"] || "",
        clientName: item.ClientName || "",
        email: item.email || "",
        userId: item.userId || "",
      })) || [];

    setClientsData(clientsDetails);
  };

  const getCredApi = async (data, clientCreds) => {
    const broker = data["Broker"];
    const clientId = data["Client ID"];
    for (const client of deleteCheckboxClients) {
      // await setDeletedUpdatedClientStatus(client["Client ID"],client["Broker"] , data);
      if (clientCreds.apiBody[broker]) {
        clientCreds.apiBody[client["Broker"]] = clientCreds.apiBody[
          client["Broker"]
        ].filter((clientApi) => clientApi["client_code"] !== client["Broker"]);
      }
    }
  };

  const getCredRows = async (data, clientCreds) => {
    // var rows = data.rows;

    //removing clientID from the data
    for (const client of deleteCheckboxClients) {
      clientCreds.rows = clientCreds.rows.filter(
        (clientData, index) => clientData["Client ID"] !== client["Client ID"]
      );
    }
  };

  function deleteSelectedClientsHandler(data, clientIdsToRemove) {
    data.rows = data.filter(
      (row) => !clientIdsToRemove.includes(row["Client ID"])
    );

    // Update apiBody by removing entries where Client ID matches
    for (const broker in data.apiBody) {
      if (data.apiBody.hasOwnProperty(broker)) {
        if (Array.isArray(data.apiBody[broker])) {
          data.apiBody[broker] = data.apiBody[broker].filter(
            (entry) => !clientIdsToRemove.includes(entry.client_code)
          );
        }
      }
    }

    return data;
  }

  const deleteSelectedClientsStoreHandler = async (selectedClients) => {
    const clientIds = selectedClients.map((item) => item["Client ID"]);

    if (clientIds.length) {
      setDeleteCheckboxClients([]);
      setClientCreds((prev) =>
        prev.filter((item) => !clientIds.includes(item["Client ID"]))
      );
      setClientsData((prev) =>
        prev.filter((item) => !clientIds.includes(item.clientId))
      );
      setUser((prev) => prev.filter((item) => !clientIds.includes(item.name)));

      let clientStatus = await ipcRenderer.invoke(
        "readMemory-ipc",
        "clientStatus"
      );

      if (Object.keys(activeWebSocketBroker).length) {
        for (let clientId of clientIds) {
          if (activeWebSocketBroker["Client ID"] === clientId) {
            store.delete("activeWebsocketBroker");
            setActiveWebSocketBroker({});
            break;
          }
        }
      }

      ///---- udpate the groupclients that clients is selected for delete in groups
      await updateGroupClientsDeletionHandler(clientIds);

      // const updatedClientStatus = clientCreds.filter(
      //   (item) => !clientIds.includes(item.name)
      // );
      const updatedClientStatus = clientStatus.filter(
        (item) => !clientIds.includes(item.name)
      );

      var ipcReqBody = {
        field: "clientStatus",
        subField: "All",
        data: updatedClientStatus,
      };

      await ipcRenderer.invoke("updateMemory-ipc", ipcReqBody);

      // const updatedClientsData = deleteSelectedClientsHandler(
      //   clientCreds,
      //   clientIds
      // );
      // const updatedClientsData = deleteSelectedClientsHandler(
      //   clientCredentials,
      //   clientIds
      // );
      // var ipcReqBody = {
      //   field: "clientCreds",
      //   subField: "All",
      //   data: updatedClientsData,
      // };

      for (let clientId of clientIds) {
        try {
          await deleteSingleClient(clientId);
          const res = await deleteClientsbyId(clientId);
        } catch (error) {
          console.log("delete client error", error);
        }
      }

      toast.success(`All Selected Clients deleted successfully.`);
      // await ipcRenderer.invoke("updateMemory-ipc", ipcReqBody);
      await loginAllClients();
      setLoading(false);
      // try {
      //   var result = await ipcRenderer.invoke("readMemory-ipc", "clientCreds");
      //   if (result) {
      //     await loginAllClients(result);
      //   }
      // } catch (error) {
      //   console.log("error in login", error);
      // }
    }
  };

  const processRef = useRef(false)
  const handleDeleteAll = async () => {
    if (processRef.current) return;
    processRef.current = true;
    setLoading(true);
    if (!deleteCheckboxClients.length) {
      // if (Array.isArray(DeleteOneData) && DeleteOneData.length === 0) {
      setClientCreds([]);
      setUser([]);
      setGroup_Clients([]);
      store.delete("clientStatus");
      store.delete("activeWebsocketBroker");
      // store.delete("clientCreds");
      store.delete("group");
      // Unsubscribe live data
      store.delete("liveData");
      try {
        const res = await deleteAllClients();
        if (res) {
          toast.success(res.message);
        }
      } catch (error) {
        console.log("delete all online clients in db", error);
      }
      try {
        await deleteAllOnlineClients();
      } catch (error) {
        console.log("delete all online clients error", error);
      }
      setIsLiveDataConnected(false);
      setClientsData([]);
      selectedClientLtp.current = "";
      setLoading(false);
    } else {
      await deleteSelectedClientsStoreHandler(deleteCheckboxClients);
      // await editDeleteContextStoreClient(DeleteOneData, deleteCheckboxClients);
    }
    processRef.current = false;
    setIsOpen(false);
  };

  const handleDownloadUploadedCients = async () => {
    // Triggering a file download for the sample file
    const result = "uploaded_clients_set";
    // var clientCreds = await ipcRenderer.invoke("readMemory-ipc", "clientCreds");
    if (clientCreds.length) {
      toast.success("File Download is complete , Check your download folder!");
      await ipcRenderer.invoke(
        "ipc-saveUploadedClientsCSV",
        result,
        clientCreds
      );
    }
  };

  const handleDownloadSampleFile = async () => {
    // Triggering a file download for the sample file
    const result = "set1";
    toast.success("File Download is complete , Check your download folder!");
    await ipcRenderer.invoke("ipc-saveSampleCSV", result);
  };

  const handleDownloadOfflineSampleFile = async () => {
    const result = "Offline";
    toast.success("File Download is complete , Check your download folder!");
    await ipcRenderer.invoke("ipc-saveSampleCSV", result);
  };

  const BulkHoldingHandler = (holding) => {
    setBulkHolding(true);
    setBulkMOdalScreen(holding);
  };

  const handleSingleDeleteHandler = async (data) => {
    const userId = localStorage.getItem("user_id");
    const res = await MutlipleDeleteHoldingHandler(userId);
    handleOfflineData();
    toast.success(res?.Message);
    setOfflineRowData([]);
    // localStorage.removeItem("offlineClient");
  };

  const handleOfflineData = async () => {
    try {
      const userId = localStorage.getItem("user_id");
      const list = await GetOfflineClient(userId);
      localStorage.setItem("offlineClient", JSON.stringify(list?.clients));
      setOfflineRowData(list?.clients || []);
    } catch (error) {
      console.error(error);
    }
  };

  useEffect(() => {
    handleOfflineData();
  }, [switch_GpCl]);

  const AddsingleClientHandler = () => {
    setSignleOfflineClient(true);
  };

  const showHandler = () => {
    setVisible(true);
  };

  const WebSocketConnectHandler = async () => {
    const activeWebSocketBrokerData = await ipcRenderer.invoke(
      "readMemory-ipc",
      "activeWebsocketBroker"
    );
    setActiveWebSocketBroker((prev) => activeWebSocketBrokerData ?? prev);
    // const rows = clientCreds || [];

    // const primary = rows.find((item) => item.isActiveWebSocket);
    // const fallback = rows.find(
    //   (item) =>
    //     ["MOSWAL"].includes(item.Broker) &&
    //     item.loginStatus === LoginStatus.LOGGED_IN
    // );

    // const activeBroker = primary || fallback;

    // if (activeBroker) {
    //   // setActiveWebSocketBroker(activeBroker);
    //   // setIsReadyToWebSocketConnection(true);
    // }
    // if (!activeWebSocketBrokerData) {
    // for (let item of clientCreds) {
    //   if (
    //     ["MOSWAL", "IIFL"].includes(item.Broker) &&
    //     item["loginStatus"] === LoginStatus.LOGGED_IN
    //   ) {
    //     // setRowData(item);
    //     setActiveWebSocketBroker(item);
    //     break;
    //   }
    // }
    // }
    setLiveDataModal(true);
  };

  const reconnectClientsHandler = async () => {
    // const result = await reconnectAllClients();
    // if (result) {
    // toast.success(result?.message);
    exchangeLiveDataHandler();
    try {
      await loginAllClients();
    } catch (error) {
      console.log("error loginclients", error);
    } finally {
      setConnectVisible(false);
    }
  };

  useEffect(() => {
    (async () => {
      const activeWebSocketBrokerData = await ipcRenderer.invoke(
        "readMemory-ipc",
        "activeWebsocketBroker"
      );
      setActiveWebSocketBroker((prev) => activeWebSocketBrokerData ?? prev);
    })();
  }, []);

  return (
    <>
      <FullPageLoader show={loading} />
      <SubmitModal
        submitVisible={submitVisible}
        setSubmitVisible={setSubmitVisible}
        file={file}
        ipcReadCSV={uploadedClientsCSVHandler}
      // ipcReadCSV={ipcReadCSV}
      ></SubmitModal>
      <CommonConfirmationModal
        isOpen={isOpen}
        title={`Delete Clients Confirmation`}
        handleClose={() => setIsOpen(false)}
        handleConfirm={handleDeleteAll}
      />
      <AddClientModal toggle={visible} setToggle={setVisible} />
      <ConnectModal
        connectVisible={connectVisible}
        setConnectVisible={setConnectVisible}
        resStatus={resStatus}
        setResStatus={setResStatus}
        validSheet={validSheet}
        setValidSheet={setValidSheet}
        loadError={loadError}
        setLoadError={setLoadError}
      />
      <div className="flex h-[72vh] flex-col overflow-hidden rounded-lg w-full border border-gray-400 shadow-sm">
        <div className="flex min-h-0 flex-1 flex-col p-3">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <button
                type="button"
                role="tab"
                aria-selected={switch_GpCl === "Online"}
                onClick={() => setswitch_GpCl("Online")}
                className={`px-2 py-1 transition-colors h-[30px] text-[12px] ${switch_GpCl === "Online"
                    ? "border-teal-800 border-2 text-teal-800 rounded-[5px] font-bold "
                    : "rounded-l-lg bg-white text-stone-700 hover:bg-stone-50"
                  }`}
              >
                Online Clients
              </button>
              {/* <button
                type="button"
                role="tab"
                aria-selected={switch_GpCl === "Offline"}
                onClick={() => setswitch_GpCl("Offline")}
                className={`min-w-[140px] px-4 py-2.5 text-base transition-colors sm:min-w-[160px] ${
                  switch_GpCl === "Offline"
                    ? "nav-primary-button rounded-r-lg"
                    : "rounded-r-lg bg-white text-stone-700 hover:bg-stone-50"
                }`}
              >
                Offline Clients
              </button> */}
            </div>
            <div className="flex flex-wrap items-center justify-end gap-2">
              {switch_GpCl === "Online" ? (
                <>
                  {!!clientCreds.length && (
                    <button
                      type="button"
                      onClick={async () => await handleDownloadUploadedCients()}
                      className="border-2 border-teal-800 rounded-[5px] p-1"
                      title="Download clients"
                    >
                      <FileDown className='text-teal-700' size={18} />
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={() => {
                      if (!clientCreds?.length) return;
                      setIsOpen(true);
                    }}
                    className="border-2 border-teal-800 rounded-[5px] p-1 "
                    title="Delete All"
                  >
                    <Trash2 className='text-red-700' size={18} />
                  </button>
                  <button
                    type="button"
                    onClick={async () => await handleDownloadSampleFile()}
                    className="border-2 border-teal-800 rounded-[5px] p-1"
                    title="Download Sample file"
                  >
                    <Download className='text-teal-700' size={18} />
                  </button>
                  <button
                    type="button"
                    title="Relogin All Accounts"
                    onClick={async () => {
                      if (!clientCreds.length) return;
                      setResStatus(true);
                      setConnectVisible(true);
                      setValidSheet(true);
                      await reconnectClientsHandler();
                    }}
                    className="border-2 border-teal-800 rounded-[5px] p-1 flex gap-1 text-[12px] font-medium align-center justify-between"
                  >
                    <WifiSync className='text-teal-700' size={18} /> Reconnect
                  </button>
                  {!!clientCreds.filter(
                    (item) =>
                      ["MOSWAL"].includes(item.Broker) &&
                      (item["loginStatus"] === LoginStatus.LOGGED_IN ||
                        item["loginStatus"] === LoginStatus.WEBSOCKET_CONNECTED)
                  ).length && (
                      <button
                        type="button"
                        onClick={() => WebSocketConnectHandler()}
                        className="border-2 border-teal-800 rounded-[5px] p-1"
                        title="WebSocket Connection"
                      >
                        <Webhook className='text-teal-800' size={18} />
                      </button>
                    )}
                  <button
                    type="button"
                    onClick={showHandler}
                    className="border-2 border-teal-800 rounded-[5px] p-1"
                    title="Add Single Client"
                  >
                    <UserPlus className='text-teal-800' size={18} />
                  </button>
                  <button
                    type="button"
                    title="Upload Online Clients"
                    className="border-2 border-teal-800 rounded-[5px] p-1"
                  >
                    <label className="m-0 flex cursor-pointer items-center justify-center">
                      <FileUp className='text-teal-800' size={18} />
                      <input
                        type="file"
                        onChange={handleFileChange}
                        id="TT"
                        name="TTFile"
                        accept=".xlsx"
                        hidden
                        value={""}
                      />
                    </label>
                  </button>
                </>
              ) : (
                <>
                  <button
                    type="button"
                    onClick={handleSingleDeleteHandler}
                    className="border-2 border-teal-800 rounded-[5px] p-1"
                    title="Delete All"
                  >
                    <img
                      src="images/DeleteOffline.svg"
                      alt=""
                      width={30}
                      height={30}
                      className="block"
                    />
                  </button>
                  <button
                    type="button"
                    title="Upload Client's Holding"
                    onClick={async () => {
                      BulkHoldingHandler("holding");
                    }}
                    className="inline-flex h-[30px] min-w-[32px] -translate-x-px items-center justify-center bg-white px-1 text-stone-700 hover:bg-stone-50"
                  >
                    <img
                      src="images/HolidingData.svg"
                      alt=""
                      width={30}
                      height={30}
                      className="block"
                    />
                  </button>
                  <button
                    type="button"
                    title="Add Single Client"
                    onClick={async () => {
                      AddsingleClientHandler();
                    }}
                    className="inline-flex h-[30px] min-w-[32px] -translate-x-px items-center justify-center bg-white px-1 text-stone-700 hover:bg-stone-50"
                  >
                    <img
                      src="images/ClientOfflineimage.svg"
                      alt=""
                      width={30}
                      height={30}
                      className="block"
                    />
                  </button>
                  <button
                    type="button"
                    title="Upload Offline Clients"
                    onClick={async () => {
                      BulkHoldingHandler("Client");
                    }}
                    className="inline-flex h-[30px] min-w-[32px] -translate-x-px items-center justify-center bg-white px-1 text-stone-700 hover:bg-stone-50"
                  >
                    <img
                      src="images/UploadClient.svg"
                      alt=""
                      width={30}
                      height={30}
                      className="block"
                    />
                  </button>
                </>
              )}
            </div>
          </div>
          {switch_GpCl === "Online" ? (
            <div className="mt-2.5 flex min-h-0 flex-1 flex-col items-center justify-start overflow-auto">
              <ClientCredsTable
                updateGroupClientsDeletionHandler={
                  updateGroupClientsDeletionHandler
                }
                loginAllClients={loginAllClients}
                isFiltering={isFiltering}
                setIsFiltering={setIsFiltering}
                switch_GpCl={switch_GpCl}
                rowData={rowData}
                setRowData={setRowData}
                activeWebSocketBroker={activeWebSocketBroker}
                setActiveWebSocketBroker={setActiveWebSocketBroker}
                isReadyToWebSocketConnection={isReadyToWebSocketConnection}
                setIsReadyToWebSocketConnection={
                  setIsReadyToWebSocketConnection
                }
              />
            </div>
          ) : (
            <div className="mt-2.5 flex min-h-0 flex-1 flex-col items-center justify-start overflow-auto">
              <OfflineClientTable
                switch_GpCl={switch_GpCl}
                handleOfflineData={handleOfflineData}
                offlineRowData={offlineRowData}
                setOfflineRowData={setOfflineRowData}
              />
            </div>
          )}
        </div>
      </div>
      <ModalBulkHolding
        setBulkHolding={setBulkHolding}
        BulkHolding={BulkHolding}
        BulkMOdalScreen={BulkMOdalScreen}
        handleDownloadOfflineSampleFile={handleDownloadOfflineSampleFile}
        handleOfflineData={handleOfflineData}
      />
      <AddSingleOfflineClient
        SignleOfflineClient={SignleOfflineClient}
        setSignleOfflineClient={setSignleOfflineClient}
        handleOfflineData={handleOfflineData}
        fileOffline={fileOffline}
      />
    </>
  );
};

export default ClientBase;

