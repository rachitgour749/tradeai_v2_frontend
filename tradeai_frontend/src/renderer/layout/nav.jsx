import { useRouter } from "next/router";
import { useState, useMemo } from "react";
import electron from "electron";
const ipcRenderer = electron.ipcRenderer || false;
import BrokerHealth from "../component/dashboard/indicator/brokerHealth";
import { useGlobalContext } from "../context/GlobalContext";
import ProfileEditor from "./ProfileEditor";


export default function Nav() {
  const router = useRouter();
  const currentRoute = router.pathname;
  const {
    loginData,
    primaryNav,
    setPlaceOrderVisible,
    setCashSymbol,
    setSymbolApi,
    setClientInputList,
    loginClientUserData,
  } = useGlobalContext();

  const handleRunCli = async () => {
    try {
      // console.log("CLI open:");
      const response = await ipcRenderer.invoke("runCli-ipc");
      // console.log("CLI executed successfully:", response, response.message);
    } catch (error) {
      // Log the error object and its properties
      console.error("Error invoking remote method:", error);
      console.error("Error details:", JSON.stringify(error, null, 2));
    }
  };

  const handleNavClick = () => {
    if (currentRoute === "/equity") {
      setPlaceOrderVisible(false);
    }
    setCashSymbol({});
    setSymbolApi("");
    setClientInputList(null);
  };

  const handleData = () => {
    const screenWidth = window.screen.width;
    const screenHeight = window.screen.height;
    const windowFeatures = `width=${screenWidth},height=${screenHeight}`;
    window.open("../images/User_manual_TradeTez.pdf", "_blank", windowFeatures);
  };

  const handleWebHook = () => {
    router.push("/Webhook");
  };

  const navItems = useMemo(() => {
    return primaryNav
      .filter((item) => item.isVisible)
      .map((item) => (
        <button
          key={item.path}
          type="button"
          onClick={() => {
            handleNavClick();
            router.push(item.path);
          }}
          className={`flex items-center py-1 w-[80px] justify-center px-3 gap-2 text-[13px] rounded-[5px] ${currentRoute === item.path ? "bg-teal-800 border border-wealth-700/40 text-[#d5b585] font-bold" : "hover:bg-teal-900/20 font-medium hover:border hover:border-teal-950 text-white"}`}
        >
          {item.name}
        </button>
      ));
  }, [primaryNav, currentRoute, handleNavClick]);

  return (
    <header className="border bg-gradient-to-r py-2 from-wealth-100 via-wealth-800 to-wealth-900 fixed top-0 z-40 flex w-full items-center justify-between border-b px-2">
      <div className="flex items-center">
        <div className="p-1 mr-8">
          <img src="/images/wealthai1_logo.svg" alt="WealthAI Logo" className="h-9 w-auto" />
        </div>
        <div className="bg-[#a8dfc9] border border-wealth-900 rounded-full flex items-center"><BrokerHealth /></div>
      </div>

      <div className="flex items-center gap-2">

        <div className="flex items-center gap-4 rounded-[8px] px-2 py-1.5 bg-wealth-900/60 border border-wealth-700/40">
          <div className="flex items-center gap-4 rounded-[8px] px-1.5 py-[5px]">{navItems}</div>
          <div
            onClick={handleWebHook}
            className={`cursor-pointer w-[80px] flex items-center justify-center text-[13px] rounded-[5px] px-2 py-1 ${currentRoute === "/Webhook"
              ? `bg-wealth-900/70 text-white border border-wealth-700/40`
              : `hover:bg-teal-900/20 font-medium hover:border hover:border-teal-950 text-white`
              }`}
          >
            Webhook
          </div>
        </div>

        <div className='px-3 py-1 h-[35px] flex items-center justify-center'>
          <p
            onClick={handleData}
            className="border-r-2 cursor-pointer text-white border-white px-2 mr-4 pr-4 font-medium text-[14px]"
          >
            Help
          </p>
          <div className="flex items-center justify-end ml-2">
            <ProfileEditor loginData={loginData} loginClientUserData={loginClientUserData} />
          </div>
        </div>
      </div>
    </header>
  );
}

