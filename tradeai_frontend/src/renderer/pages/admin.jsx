import electron from "electron";
import React, {
  useEffect,
  useState,
} from "react";

const ipcRenderer = electron.ipcRenderer || false;

import { useRouter } from "next/router";

import SidebarComp from "../component/admin/sideBar/sideBar";
import ClientBase from "../component/admin/clients/clientBase";
import GroupBase from "../component/admin/groups/groupBase";
import SmtpConfig from "../component/admin/email/smtpConfig";
import EmailTemplate from "../component/admin/email/emailTemplate";
import ProfileBase from "../component/admin/profile/ProfileBase";
import SubscriptionBase from "../component/admin/subscription/subscriptionBase";
import { useGlobalContext } from "../context/GlobalContext";
import MarketDataBase from "../component/admin/marketData/marketDataBase";
import SettingsTemplate from "../component/admin/settings/SettingsTemplate";
import RiskModal from "../component/auth/login/Modal";
import DealersBase from "../component/admin/dealers/DealersBase";

const getAdminComponent = (adminComponent) => {
  switch (adminComponent) {
    case "userInfo":
      return <ProfileBase />;
    case "subscription":
      return <SubscriptionBase />;
    case "clients":
      return <ClientBase />;
    case "groups":
      return <GroupBase />;
    case "smtpConfig":
      return <SmtpConfig />;
    case "emailTemplate":
      return <EmailTemplate />;
    case "marketData":
      return <MarketDataBase />;
    case "settings":
      return <SettingsTemplate />;
    case "dealers":
      return <DealersBase />;
    default:
      return <ProfileBase />;
  }
};

const breadCrumbHeader = {
  userInfo: "User",
  clients: "Clients",
  groups: "Groups",
  smtpConfig: "Email",
  emailTemplate: "Email",
  marketData: "Market Data",
  settings: "Settings",
  dealers: "Dealers",
};

const Admin = () => {
  const router = useRouter();
  const { state } = router?.query;
  const [showModal, setShowModal] = useState(false);
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);

  const { adminComponent, setAdminComponent } = useGlobalContext();

  useEffect(() => {
    if (!state) return;
    setAdminComponent(state);
  }, [state]);

  useEffect(() => {
    //event-listener to main process to logout explicitly
    ipcRenderer.on("logout.signal", (event, data) => {
      router.push("/home");
    });
  }, [router]);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const hasVisited = window.sessionStorage.getItem("hasVisited");

    if (!hasVisited) {
      setShowModal(true);
    }
  }, []);

  return (
    <div className="w-full px-4 py-3">
      <div className="flex h-[calc(100vh-130px)] w-full gap-4 overflow-hidden">
        <div
          className={`h-full flex-shrink-0 transition-all duration-200 ${
            isSidebarCollapsed ? "w-[60px]" : "w-[250px]"
          }`}
        >
          <SidebarComp
            state={state}
            collapsed={isSidebarCollapsed}
            onCollapsedChange={setIsSidebarCollapsed}
          />
        </div>
        {showModal && <RiskModal toggle={showModal} setToggle={setShowModal} />}
        <main className="flex min-w-0 flex-1 flex-col overflow-hidden rounded-lg border border-stone-200 bg-white p-4 shadow-sm">
          <div className="pageHeader">{breadCrumbHeader[adminComponent]}</div>
          <div className="mt-3 min-h-0 flex-1 overflow-auto">
            {getAdminComponent(adminComponent)}
          </div>
        </main>
      </div>
    </div>
  );
};

export default Admin;

