import { useEffect, useState } from "react";
import { useGlobalContext } from "../../../context/GlobalContext";
import {
  ChevronLeft,
  ChevronRight,
  CircleHelp,
  Eraser,
  Mail,
  Settings,
  ShieldUser,
  UserRound,
  Users,
  UserCog,
} from "lucide-react";

const SidebarComp = ({ state, collapsed, onCollapsedChange }) => {
  const { adminComponent, setAdminComponent, loginData } = useGlobalContext();
  const [isActiveTab, setIsActiveTab] = useState(adminComponent || "clients");

  const handleCollapsedChange = () => {
    onCollapsedChange?.(!collapsed);
  };

  const tabSelectorHandler = (tabName) => {
    setAdminComponent(tabName);
    setIsActiveTab(tabName);
  };

  useEffect(() => {
    if (!state) return;
    setIsActiveTab(state);
  }, [state]);

  const sidebarItems = [
    { key: "userInfo", label: "User Information", icon: UserRound },
    { key: "clients", label: "Client Management", icon: Users },
    { key: "groups", label: "Group Management", icon: UserCog },
    // { key: "smtpConfig", label: "Email Configuration", icon: Mail },
    ...(loginData?.is_sub_broker
      ? [{ key: "dealers", label: "Dealers Management", icon: ShieldUser }]
      : []),
    { key: "settings", label: "Settings", icon: Settings },
    // { key: "FAQ", label: "FAQ", icon: CircleHelp },
    // { key: "board", label: "Clear All", icon: Eraser },
  ];

  return (
    <aside
      className={`sidebar-container h-full rounded-lg border border-stone-200 bg-white shadow-sm transition-all duration-200 ${
        collapsed ? "w-[60px]" : "w-[250px]"
      }`}
    >
      <div className="flex items-center justify-between border-b border-stone-200 px-3.5 py-3">
        {!collapsed && (
          <h2 className="text-[15px] font-bold uppercase text-teal-900">
            Admin
          </h2>
        )}
        <button
          type="button"
          onClick={handleCollapsedChange}
          className="inline-flex h-7 w-7 items-center justify-center rounded-full bg-wealth-800 text-[#cca87f] transition-colors hover:bg-wealth-900"
          aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          {collapsed ? <ChevronRight size={18}  /> : <ChevronLeft size={18} />}
        </button>
      </div>

      <nav className="flex flex-col gap-1 p-2">
        {sidebarItems.map((item) => {
          const isActive = isActiveTab === item.key;
          const Icon = item.icon;

          return (
            <button
              key={item.key}
              type="button"
              onClick={() => tabSelectorHandler(item.key)}
              className={`flex w-full h-[40px] justify-start items-center rounded-md px-3 py-2.5 text-sm transition-colors ${
                collapsed ? "justify-center" : "gap-2"
              } ${
                isActive
                  ? "bg-wealth-900 text-[#cca87f]"
                  : "text-stone-700 hover:bg-wealth-800/10 hover:border hover:border-wealth-900"
              }`}
              title={collapsed ? item.label : undefined}
            >
              <Icon size={17} className={isActive ? "text-[#cca87f]" : ""} />
              {!collapsed && <span className="font-medium">{item.label}</span>}
            </button>
          );
        })}
      </nav>
    </aside>
  );
};

export default SidebarComp;

