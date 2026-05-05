import { useState, useMemo, useEffect } from "react";
import { toast } from "react-toastify";

import ClientForm from "./clientForm";
import electron from "electron";
import { useGlobalContext } from "../../../context/GlobalContext";
import { message } from "../../../constant/message";
import { clientsState } from "../../../helpers";
import {
  singleClientConnection,
  singleClientUpload,
} from "@services/transactions/transactions.service";
import {
  brokerLogoFormatHandler,
  DOBPattern,
  isValidDOB,
  IsValidEmail,
  warnMessage,
} from "../../../constant/constant";
import { X, Info } from "lucide-react";

const ipcRenderer = electron.ipcRenderer || false;

const commonFields = [
  {
    label: "Client ID",
    field: "Client ID",
    placeHolder: "client id",
    value: "text",
  },
  {
    label: "Client Name",
    field: "ClientName",
    placeHolder: "client name",
    value: "text",
    isMandatory: false,
  },
  { label: "Api Key", field: "apiKey", placeHolder: "api key", value: "text" },
];

const additionalCommonFields = [
  {
    label: "Proxy IP",
    field: "proxy_ip",
    placeHolder: "proxy ip",
    value: "text",
    isMandatory: false,
  },
  {
    label: "Port",
    field: "port",
    placeHolder: "port",
    value: "text",
    isMandatory: false,
  },
  {
    label: "Proxy Username",
    field: "proxy_username",
    placeHolder: "proxy username",
    value: "text",
    isMandatory: false,
  },
  {
    label: "Proxy Password",
    field: "proxy_password",
    placeHolder: "proxy password",
    value: "text",
    isMandatory: false,
  },
];

const lastCommonFields = [
  {
    label: "Email",
    field: "email",
    placeHolder: "email",
    value: "email",
    isMandatory: false,
  },
];

const brokerSpecificFields = {
  IIFL: [
    {
      label: "Secret Key",
      field: "secretKey",
      placeHolder: "secret key",
      value: "text",
    },
  ],
  SMCACE: [
    {
      label: "Secret Key",
      field: "secretKey",
      placeHolder: "secret key",
      value: "text",
    },
    { label: "TOTP", field: "totp", placeHolder: "totp", value: "text" },
    {
      label: "Password",
      field: "password",
      placeHolder: "password",
      value: "text",
    },
  ],
  SMC: [
    {
      label: "Secret Key",
      field: "secretKey",
      placeHolder: "secret key",
      value: "text",
    },
  ],
  MOSWAL: [
    {
      label: "Password",
      field: "password",
      placeHolder: "password",
      value: "text",
    },
    { label: "DOB", field: "dob", placeHolder: "DDMMYYYY", value: "number" },
    { label: "TOTP", field: "totp", placeHolder: "totp", value: "text" },
  ],
  FPAISA: [
    { label: "TOTP", field: "totp", placeHolder: "totp", value: "text" },
    {
      label: "App Name",
      field: "appName",
      placeHolder: "app name",
      value: "text",
    },
    {
      label: "App Source",
      field: "appSource",
      placeHolder: "app source",
      value: "text",
    },
    { label: "Pin", field: "pin", placeHolder: "pin", value: "text" },
    {
      label: "Encryption Key",
      field: "encKey",
      placeHolder: "encryption key",
      value: "text",
    },
  ],
  ANGELONE: [
    {
      label: "Password",
      field: "password",
      placeHolder: "password",
      value: "text",
    },
    { label: "TOTP", field: "totp", placeHolder: "totp", value: "text" },
  ],
  SHAREKHAN: [
    {
      label: "Password",
      field: "password",
      placeHolder: "password",
      value: "text",
    },
    { label: "TOTP", field: "totp", placeHolder: "totp", value: "text" },
    {
      label: "Secret Key",
      field: "secretKey",
      placeHolder: "secret key",
      value: "text",
    },
  ],
  ICICI: [
    {
      label: "Password",
      field: "password",
      placeHolder: "password",
      value: "text",
    },
    { label: "TOTP", field: "totp", placeHolder: "totp", value: "text" },
    {
      label: "Secret Key",
      field: "secretKey",
      placeHolder: "secret Key",
      value: "text",
    },
  ],
  KOTAK: [
    { label: "TOTP", field: "totp", placeHolder: "totp", value: "text" },
    {
      label: "Consumer key",
      field: "consumerKey",
      placeHolder: "consumer key",
      value: "text",
    },
    {
      label: "Mobile No.",
      field: "mobileNumber",
      placeHolder: "mobile number",
      value: "number",
    },
    { label: "UCC", field: "ucc", placeHolder: "ucc", value: "text" },
    { label: "MPIN", field: "mpin", placeHolder: "mpin", value: "text" },
  ],
  IIFLONT: [
    {
      label: "Password",
      field: "password",
      placeHolder: "password",
      value: "text",
    },
    {
      label: "Secret Key",
      field: "secretKey",
      placeHolder: "secret key",
      value: "text",
    },
    { label: "TOTP", field: "totp", placeHolder: "totp", value: "text" },
  ],
};

const createBrokerFields = (broker) => [
  ...commonFields,
  ...(brokerSpecificFields[broker] || []),
  ...lastCommonFields,
  ...additionalCommonFields,
];

const brokerArrays = {
  IIFL: createBrokerFields("IIFL"),
  SMC: createBrokerFields("SMC"),
  SMCACE: createBrokerFields("SMCACE"),
  MOSWAL: createBrokerFields("MOSWAL"),
  FPAISA: createBrokerFields("FPAISA"),
  ANGELONE: createBrokerFields("ANGELONE"),
  SHAREKHAN: createBrokerFields("SHAREKHAN"),
  ICICI: createBrokerFields("ICICI"),
  KOTAK: createBrokerFields("KOTAK").filter(
    (item) => item.field !== "apiKey" && item.field !== "Client ID"
  ),
  IIFLONT: createBrokerFields("IIFLONT"),
};

const initialState = {
  "Client ID": "",
  apiKey: "",
  email: "",
  password: "",
  dob: "",
  totp: "",
};

export default function AddClientModal({ toggle, setToggle }) {
  const [selected, setSelected] = useState("MOSWAL");
  const [loading, setLoading] = useState(false);
  const [fieldError, setFieldError] = useState("");
  const [formState, setFormState] = useState(initialState);
  const [isComingSoon, setIsComingSoon] = useState(false);

  const {
    setClientCreds,
    clientCreds,
    loginData,
    setGroup_Clients,
    setClientsData,
    setUser,
  } = useGlobalContext();

  const resetState = () => setFormState(initialState);
  const fields = brokerArrays[selected] || [];

  const handleInputChange = (field, e) => {
    setFormState((prev) => ({ ...prev, [field]: e.target.value }));
  };

  useEffect(() => {
    setIsComingSoon(selected === "FPAISA" || selected === "ICICI");
    const formFields = brokerArrays[selected] || [];
    const updateFormState = formFields.reduce((acc, { field }) => {
      acc[field] = "";
      return acc;
    }, {});
    setFormState(updateFormState);
  }, [selected]);

  const closeHandler = () => {
    setToggle(false);
    setSelected("MOSWAL");
    setFieldError("");
  };

  const MenuItems = [
    { key: "MOSWAL", label: "MOSWAL", isComingSoon: false },
    { key: "IIFL", label: "IIFL (XTS)", isComingSoon: false },
    { key: "IIFLONT", label: "IIFL (ONT)", isComingSoon: false },
    { key: "ANGELONE", label: "AngelOne", isComingSoon: false },
    { key: "SHAREKHAN", label: "SHAREKHAN", isComingSoon: false },
    { key: "KOTAK", label: "KOTAK", isComingSoon: false },
    { key: "SMCACE", label: "SMC (Ace)", isComingSoon: false },
    { key: "SMC", label: "SMC (XTS)", isComingSoon: false },
    { key: "FPAISA", label: "5Paisa", isComingSoon: true },
    { key: "ICICI", label: "ICICI", isComingSoon: true },
  ];

  const formApiBodyClient = ({
    "Client ID": client_code,
    apiKey,
    secretKey,
    password,
    dob,
    totp,
    email,
    ClientName,
    consumerKey = "",
    mobileNumber = "",
    ucc = "",
    mpin = "",
  }) => ({
    client_code,
    apiKey,
    ...(secretKey && { secretKey }),
    password,
    dob,
    totp,
    email,
    ClientName,
    ...(consumerKey && { consumerKey }),
    ...(mobileNumber && { mobileNumber }),
    ...(ucc && { ucc }),
    ...(mpin && { mpin }),
  });

  const singleClientFormPayload = ({
    "Client ID": client_code,
    apiKey,
    secretKey,
    password,
    dob,
    totp,
    email,
    ClientName,
    consumerKey = "",
    mobileNumber = "",
    ucc = "",
    mpin = "",
    proxy_ip = "",
    port = "",
    proxy_username = "",
    proxy_password = "",
  }) => ({
    client_id: client_code,
    client_name: ClientName,
    broker: selected,
    apiKey: apiKey,
    secretKey: secretKey || "X",
    password: password,
    dob: dob,
    totp: totp,
    appName: "X",
    appSource: "X",
    pin: "X",
    email: email,
    encKey: "X",
    userId: "X",
    isActiveWebSocket: false,
    marketSecretKey: "X",
    marketApiKey: "X",
    consumerKey,
    mobileNumber,
    ucc,
    mpin,
    proxy_ip,
    port,
    proxy_username,
    proxy_password,
  });

  const isDisabledSubmit = useMemo(() => {
    if (!formState) return true;
    const { email, ClientName, proxy_ip, port, proxy_username, proxy_password, ...rest } = formState;
    return !Object.values(rest).every((value) => String(value)?.trim() !== "");
  }, [formState]);

  const handleSubmit = async () => {
    if (formState?.email && !IsValidEmail(formState.email)) {
      setFieldError("Please enter valid email address");
      return;
    }
    if (formState?.dob && (!DOBPattern.test(formState.dob) || !isValidDOB(formState.dob))) {
      setFieldError("Please enter a valid DOB in DDMMYYYY format");
      return;
    }
    setFieldError("");

    if (loginData && clientCreds.length >= loginData?.allowed_clients) {
      setToggle(false);
      resetState();
      toast.warn(warnMessage.client_limit);
      return;
    }

    setLoading(true);
    try {
      const body = { [selected]: [formApiBodyClient({ ...formState, Broker: selected })] };
      const payload = singleClientFormPayload(formState);

      const [connectionRes, uploadRes] = await Promise.all([
        singleClientConnection(body),
        singleClientUpload({ ...payload, dealer_id: loginData?.user_id })
      ]);

      const singleRes = clientsState([connectionRes.data]);
      const isSuccess = singleRes[0]?.status === "success";

      if (uploadRes && Array.isArray(uploadRes.rows)) {
        const clientsDetails = uploadRes.rows.map((item) => ({
          clientId: item["Client ID"] || "",
          clientName: item.ClientName || "",
          email: item.email || "",
          userId: item.userId || "",
        }));
        setClientsData(clientsDetails);
        setClientCreds(uploadRes.rows);
      }

      const existingStatus = await ipcRenderer.invoke("readMemory-ipc", "clientStatus") || [];
      const updatedStatus = [
        ...existingStatus.filter(c => c.name !== formState["Client ID"]),
        ...singleRes
      ].map((item, idx) => ({ ...item, id: idx + 1 }));

      await ipcRenderer.invoke("set-clientStatusApiRes", { apiStatus: updatedStatus });
      setUser(updatedStatus);

      let groupData = await ipcRenderer.invoke("readMemory-ipc", "group") || { default: [] };
      if (!groupData.default.includes(formState["Client ID"])) {
        groupData.default.push(formState["Client ID"]);
        await ipcRenderer.invoke("updateMemory-ipc", { field: "group", subField: "All", data: groupData });
        setGroup_Clients(groupData);
      }

      if (isSuccess) toast.success(`${selected} ${message.client_added}`);
      else toast.error(message.wrong_credetial);

    } catch (error) {
      console.error("Single client add failed:", error);
      toast.error("Failed to add client. Please try again.");
    } finally {
      setLoading(false);
      setToggle(false);
      resetState();
    }
  };

  if (!toggle) return null;

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center bg-slate-900/60 backdrop-blur-[2px]">
      <div className="relative flex h-full max-h-[650px] w-full max-w-[750px] flex-col overflow-hidden rounded-[8px] bg-white shadow-2xl transition-all">
        
        {/* Decorative Background Blobs - Circle Type Glow */}
        <div className="pointer-events-none absolute left-[20px] top-[40px] z-0 h-[400px] w-[400px] rounded-full bg-[radial-gradient(circle,_rgba(20,184,166,0.15)_0%,_rgba(20,184,166,0)_70%)] blur-[40px]" />
        <div className="pointer-events-none absolute bottom-[40px] right-[30px] z-0 h-[400px] w-[400px] rounded-full bg-[radial-gradient(circle,_rgba(249,115,22,0.15)_0%,_rgba(249,115,22,0)_70%)] blur-[40px]" />

        {/* Content Container (Ensure higher z-index than blobs) */}
        <div className="relative z-10 flex h-full flex-col">
          {/* Header */}
          <header className="flex items-center justify-between border-b border-slate-100 backdrop-blur-md px-5  bg-wealth-900 py-2">
            <h2 className="text-xl font-bold tracking-tight text-[#d0b190]">Add Client</h2>
            <button
              onClick={closeHandler}
              className="rounded-full p-2 text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-600"
            >
              <X size={20} />
            </button>
          </header>

        <div className="flex flex-1 overflow-hidden">
          {/* Sidebar */}
          <aside className="w-[250px] overflow-y-auto border-r border-slate-100  p-4">
            <h3 className="mb-4 px-3 text-xs font-bold uppercase tracking-wider text-slate-500">Select Broker</h3>
            <nav className="space-y-1">
              {MenuItems.map((item) => {
                const isActive = selected === item.key;
                return (
                  <button
                    key={item.key}
                    disabled={item.isComingSoon}
                    onClick={() => setSelected(item.key)}
                    className={`flex w-full items-center gap-3 rounded-[6px] px-3 py-2 transition-all duration-200 ${
                      isActive
                        ? "bg-wealth-800 text-white shadow-lg shadow-wealth-800/20"
                        : item.isComingSoon
                        ? "cursor-not-allowed opacity-40"
                        : "text-slate-600 hover:bg-white hover:text-wealth-800 hover:shadow-sm"
                    }`}
                  >
                    <div className={`flex h-5 w-5 items-center justify-center rounded-lg bg-white p-1 shadow-sm ${isActive ? "bg-white/20" : ""}`}>
                      <img
                        src={brokerLogoFormatHandler(item.key.toLowerCase())}
                        alt=""
                        className="h-full w-full object-contain"
                      />
                    </div>
                    <div className="flex flex-col items-start leading-tight">
                      <span className={`text-[13px] font-bold ${isActive ? "text-white" : ""}`}>{item.label}</span>
                      {item.isComingSoon && <span className="text-[10px] font-medium text-slate-400">Coming soon</span>}
                    </div>
                  </button>
                );
              })}
            </nav>
          </aside>

          {/* Form Area */}
          <main className="flex-1 overflow-y-auto">
            {isComingSoon ? (
              <div className="flex h-full flex-col items-center justify-center p-12 text-center">
                <div className="mb-4 rounded-full bg-slate-50 p-6 text-slate-300">
                  <Info size={48} />
                </div>
                <h4 className="text-xl font-bold text-slate-800">Coming Soon</h4>
                <p className="mt-2 text-slate-500">We're working hard to integrate {selected} with our platform.</p>
              </div>
            ) : (
              <ClientForm
                handleInputChange={handleInputChange}
                loading={loading}
                fields={fields}
                formState={formState}
                error={fieldError}
              />
            )}
          </main>
        </div>

        {/* Footer */}
        {!isComingSoon && (
          <footer className="flex items-center justify-end gap-3 border-t border-slate-100 bg-slate-50/30 px-8 py-2">
            <button
              onClick={closeHandler}
              className="rounded-[5px] px-4 py-1.5 text-sm border border-red-600 font-bold text-red-500 transition-colors hover:bg-red-600 hover:text-white"
            >
              Cancel
            </button>
            <button
              onClick={handleSubmit}
              disabled={isDisabledSubmit || loading}
              className={`min-w-[140px] rounded-[5px] px-5  py-1.5 text-sm font-bold transition-all ${
                isDisabledSubmit || loading
                  ? "cursor-not-allowed bg-slate-200 text-slate-400"
                  : "bg-wealth-800 text-white shadow-lg shadow-wealth-800/20 hover:scale-[1.02] active:scale-[0.98]"
              }`}
            >
              {loading ? "Processing..." : "Submit"}
            </button>
          </footer>
        )}
        </div>
      </div>
    </div>
  );
}

