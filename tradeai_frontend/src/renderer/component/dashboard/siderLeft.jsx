import { useState, useRef, memo } from "react";
import Groups from "./L-sider-comp/group";
import ClientStatusSelector from "./L-sider-comp/clientStatusSelector";

function SiderLeft(props) {
  const [showGrpClient, setShowGrpClient] = useState(true);
  const [selectedClients, setSelectedClients] = useState([]);

  const originalUsers = useRef([]);

  return (
    <aside
      className={`fixed left-0 top-[120px] z-30 h-[calc(100vh-170px)] w-[300px] rounded-r-xl border border-stone-200 bg-white shadow-md transition-transform duration-300 ease-in-out ${
        props.collapsed ? "translate-x-0" : "-translate-x-full"
      }`}
    >
      <article className="flex h-full flex-col overflow-hidden">
        <header className="flex items-center justify-between gap-2 border-b border-slate-200/80 px-2 py-2">
          <nav
            className="flex flex-1 flex-wrap items-center gap-1"
            aria-label="Clients or groups"
          >
            <div className="flex items-center p-2">
              <button
                type="button"
                className={`min-w-[80px] rounded-lg px-3 py-2 text-center text-sm font-medium transition-colors ${
                  showGrpClient ? "primary-button" : "text-slate-700 hover:bg-slate-100"
                }`}
                onClick={() => setShowGrpClient(true)}
              >
                Clients
              </button>
              <button
                type="button"
                className={`min-w-[80px] rounded-lg px-3 py-2 text-center text-sm font-medium transition-colors ${
                  !showGrpClient ? "primary-button" : "text-slate-700 hover:bg-slate-100"
                }`}
                onClick={() => setShowGrpClient(false)}
              >
                Groups
              </button>
            </div>
          </nav>
          <button
            type="button"
            className="shrink-0 rounded-md p-1 hover:bg-slate-100"
            onClick={() => props?.setCollapsed(!props?.collapsed)}
            aria-label={props.collapsed ? "Collapse clients sidebar" : "Expand clients sidebar"}
          >
            <img src="../images/arrow.svg" width={20} id="svgImage" alt="" />
          </button>
        </header>

        <div className="flex min-h-0 flex-1 flex-col overflow-hidden p-0">
          <div className="flex min-h-0 justify-center overflow-hidden">
            {showGrpClient ? (
              <ClientStatusSelector
                selectedClients={selectedClients}
                setSelectedClients={setSelectedClients}
                originalUsers={originalUsers}
              />
            ) : (
              <Groups />
            )}
          </div>
        </div>
      </article>
    </aside>
  );
}

export default memo(SiderLeft);

