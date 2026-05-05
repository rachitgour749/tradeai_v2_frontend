import OrderInputGroups from "./OrderInputGroups";
import CashEquityGroups from "./CashEquityGroups";
import { useGlobalContext } from "../../../../../context/GlobalContext";
import Multiselect from "multiselect-react-dropdown";
import { IconPlus } from "@tabler/icons-react";

function GroupOrder({
  apiBody,
  clients,
  groupInputList,
  setGroupInputList,
  buySell,
  checkValid,
  cashEquity = false,
  setCheckValid,
  groupData,
  setGroupData,
  groupListData,
  selectedStockLiveData,
}) {
  const {
    singleLtp,
    group_Clients,
    selectedGroup,
    setSelectedGroup,
    addClients,
    switch_GpCl,
    setswitch_GpCl,
    qty,
    setQty,
    equityQty,
    setEquityQty,
  } = useGlobalContext();

  const groupQtyAddEnabled =
    qty > 0 &&
    selectedGroup.length > 0 &&
    (!cashEquity || !!selectedStockLiveData?.LTP);

  const groupBulkQtyEnabled =
    equityQty > 0 &&
    !!groupData?.length &&
    (!cashEquity || !!selectedStockLiveData?.LTP);

  const subSectionHeightClass = singleLtp
    ? "min-h-[calc(100vh-240px)]"
    : "min-h-[calc(100vh-160px)]";

  return (
    <>
      <div className="w-full max-w-[59vw] min-w-0">
        <section className="flex w-full flex-grow flex-col bg-white rounded-lg border border-slate-200 shadow-sm overflow-hidden">
          <header className="border-b border-slate-200 bg-slate-50 px-3 py-1.5">
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setswitch_GpCl("client")}
                className={`rounded-lg px-4 py-2 text-sm font-semibold transition-colors ${
                  switch_GpCl === "client"
                    ? "bg-teal-700 text-white"
                    : "text-slate-700 hover:bg-slate-200"
                }`}
              >
                Clients
              </button>
              <button
                type="button"
                onClick={() => setswitch_GpCl("group")}
                className={`rounded-lg px-4 py-2 text-sm font-semibold transition-colors ${
                  switch_GpCl === "group"
                    ? "bg-teal-700 text-white"
                    : "text-slate-700 hover:bg-slate-200"
                }`}
              >
                Groups
              </button>
            </div>
          </header>

          <div className="flex flex-wrap items-end gap-3 border-b border-slate-100 px-4 py-3">
            <div className="flex-1 min-w-[200px]">
              <div className="groupDropDown">
                <Multiselect
                  isObject={false}
                  onKeyPressFn={function noRefCheck() {}}
                  onRemove={(item) => {
                    setSelectedGroup([...item]);
                  }}
                  onSearch={function noRefCheck() {}}
                  selectedValues={selectedGroup}
                  singleSelect={true}
                  onSelect={(item) => {
                    apiBody.current = {
                      ...apiBody.current,
                      ...{ clients: item },
                    };
                    setSelectedGroup(item);
                  }}
                  options={Object?.keys(group_Clients)}
                  placeholder="Select Group"
                />
              </div>
            </div>

            <div className="flex items-end gap-3">
              <div className="flex flex-col gap-1">
                <label className="text-xs font-semibold text-slate-600 uppercase tracking-wider">
                  {!cashEquity ? "Total Qty" : "% Cash + Invested"}
                </label>
                <input
                  type="number"
                  className="w-24 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-900 shadow-sm outline-none transition-all hover:border-slate-400 focus:border-emerald-500 focus:ring-2 focus:ring-emerald-500/10"
                  onChange={(event) => {
                    apiBody.current = {
                      ...apiBody.current,
                      qty: Number(event.target.value),
                    };
                    setQty(apiBody.current.qty);
                  }}
                />
              </div>

              <button
                type="button"
                className={`rounded-lg px-4 py-2 text-sm font-semibold shadow-sm transition-all duration-200 ${
                  groupQtyAddEnabled
                    ? "bg-emerald-600 text-white hover:bg-emerald-700 hover:shadow-md active:shadow-sm"
                    : "bg-slate-200 text-slate-400 cursor-not-allowed"
                }`}
                disabled={!groupQtyAddEnabled}
                onClick={() => {
                  if (cashEquity) {
                    groupListData();
                  }
                  addClients();
                  setCheckValid(!checkValid);
                }}
              >
                Add
              </button>
            </div>

            <div className="flex items-end gap-3">
              <div className="flex flex-col gap-1">
                <label className="text-xs font-semibold text-slate-600 uppercase tracking-wider">
                  Total Qty
                </label>
                <input
                  type="number"
                  className="w-24 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-900 shadow-sm outline-none transition-all hover:border-slate-400 focus:border-emerald-500 focus:ring-2 focus:ring-emerald-500/10"
                  onChange={(event) => {
                    setEquityQty(event.target.value);
                  }}
                />
              </div>

              <button
                type="button"
                className={`rounded-lg px-4 py-2 text-sm font-semibold shadow-sm transition-all duration-200 ${
                  groupBulkQtyEnabled
                    ? "bg-emerald-600 text-white hover:bg-emerald-700 hover:shadow-md active:shadow-sm"
                    : "bg-slate-200 text-slate-400 cursor-not-allowed"
                }`}
                disabled={!groupBulkQtyEnabled}
                onClick={() => {
                  if (equityQty > 0 && groupData?.length) {
                    setGroupData((prev) =>
                      prev.map((item) => ({
                        ...item,
                        shares_qty_with_invested:
                          item.shares_qty_with_invested === "NA"
                            ? "NA"
                            : +equityQty,
                      }))
                    );
                  }
                }}
              >
                Add
              </button>
            </div>
          </div>

          <main className="flex-1 overflow-auto p-2">
            {!cashEquity ? (
              <OrderInputGroups
                groupInputList={groupInputList}
                setGroupInputList={setGroupInputList}
              />
            ) : (
              <CashEquityGroups
                groupData={groupData}
                setGroupInputList={setGroupInputList}
              />
            )}
          </main>
        </section>
      </div>
    </>
  );
}

export default GroupOrder;

