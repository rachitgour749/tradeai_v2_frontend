import React, { useState, useEffect, useCallback } from "react";
import electron from "electron";
const ipcRenderer = electron.ipcRenderer || false;
import { IconTrash, IconEye, IconPencil, IconChevronLeft, IconChevronRight } from "@tabler/icons-react";
import CreateGroup from "./components/createGroup";
import { useGlobalContext } from "../../../context/GlobalContext";
import FilterSearch from "../../hooks/filterSearch";
import ShowClients from "./components/showClients";
import EditGroup from "./components/editGroup";
import CommonConfirmationModal from "../../common/CommonConfirmationModal";

function GroupBase() {
  const [createVisible, setCreateVisible] = useState(false);
  const { group_Clients, setGroup_Clients } = useGlobalContext();

  const [forceRender, setForceRender] = useState(false);

  const [clientsVisible, setClientsVisible] = useState(false);
  const [editVisible, setEditVisible] = useState(false);
  const [clickedGroup, setClickedGroup] = useState("default");
  const [rowData, setRowData] = useState(group_Clients);
  const [isOpen, setIsOpen] = useState(false);

  // Pagination states
  const [page, setPage] = useState(1);
  const rowsPerPage = 6;

  const handleFilterChange = (filteredData) => {
    setRowData(filteredData);
    setPage(1); // Reset to first page on filter
  };

  let groupKeys = group_Clients ? Object.keys(rowData) : [];

  useEffect(() => {
    setRowData(group_Clients);
  }, [group_Clients]);

  const removeGroup = useCallback(() => {
    const groupKey = clickedGroup;
    if (groupKey === "default") {
      return;
    }

    const updatedGroupData = { ...group_Clients };
    const currentGroupClient = updatedGroupData[groupKey] || [];
    const defaultGroupClient = updatedGroupData["default"];
    updatedGroupData["default"] = defaultGroupClient.concat(currentGroupClient);

    delete updatedGroupData[groupKey];

    updateGroupMemory(updatedGroupData);
    setForceRender(!forceRender);
    setIsOpen(false);
  }, [clickedGroup, group_Clients]);

  const updateGroupMemory = async (groupData) => {
    const ipcReqBody = {
      field: "group",
      subField: "All",
      data: groupData,
    };

    setGroup_Clients(groupData);
    var memoryResult = await ipcRenderer.invoke("updateMemory-ipc", ipcReqBody);
  };

  // Pagination logic
  const totalPages = Math.ceil(groupKeys.length / rowsPerPage);
  const paginatedKeys = groupKeys.slice((page - 1) * rowsPerPage, page * rowsPerPage);

  return (
    <>
      {group_Clients ? (
        <CreateGroup
          setCreateVisible={setCreateVisible}
          createVisible={createVisible}
          updateGroupMemory={updateGroupMemory}
        />
      ) : (
        ""
      )}
      <CommonConfirmationModal
        isOpen={isOpen}
        title={`Delete Group Confirmation`}
        handleClose={() => setIsOpen(false)}
        handleConfirm={removeGroup}
      />
      <div className="w-full border border-gray-400 rounded-[6px] px-4 py-2 h-full">
          <div className="pt-2">
            <div className="flex justify-between items-center">
              <div>
                <h4 className="text-xl font-bold text-stone-800 m-0">Group Management</h4>
              </div>

              <div className="flex flex-row items-center gap-4">
                <div className="mb-0">
                  <FilterSearch
                    data={group_Clients}
                    fieldToFilter="Group Name"
                    onFilterChange={handleFilterChange}
                  />
                </div>
                <div>
                  <button
                    className="bg-wealth-800 hover:bg-wealth-900 text-white font-medium py-1.5 px-4 rounded-md transition-colors w-40 text-sm"
                    onClick={() => setCreateVisible(true)}
                  >
                    Create Group
                  </button>
                </div>
              </div>
            </div>
          </div>

          <div className="pt-2">
            {group_Clients ? (
              <ShowClients
                clickedGroup={clickedGroup}
                clientsVisible={clientsVisible}
                setClientsVisible={setClientsVisible}
              />
            ) : (
              ""
            )}
            {group_Clients ? (
              <EditGroup
                clickedGroup={clickedGroup}
                setClickedGroup={setClickedGroup}
                editVisible={editVisible}
                setEditVisible={setEditVisible}
                updateGroupMemory={updateGroupMemory}
              />
            ) : (
              ""
            )}
            
            <div className="w-full mt-4 bg-white rounded-lg border border-stone-400 overflow-hidden">
              <div className="overflow-x-auto">
                <table className="w-full text-sm text-left text-stone-600">
                  <thead className="text-xs text-stone-700 uppercase bg-stone-200 border-b border-stone-400">
                    <tr>
                      <th scope="col" className="px-6 py-2 font-semibold text-center w-[150px]">
                        Group ID
                      </th>
                      <th scope="col" className="px-6 py-2 font-semibold text-center">
                        Group Name
                      </th>
                      <th scope="col" className="px-6 py-2 font-semibold text-center w-40">
                        Action
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {Array.isArray(paginatedKeys) && paginatedKeys.length > 0 ? (
                      paginatedKeys.map((item, index) => {
                        const globalIndex = (page - 1) * rowsPerPage + index + 1;
                        return (
                          <tr 
                            key={item.toString()} 
                            className="bg-white border-b border-stone-100 hover:bg-stone-50 transition-colors"
                          >
                            <td className="px-6 py-4 text-center font-medium">
                              {globalIndex}
                            </td>
                            <td className="px-6 py-4 text-center text-stone-800 font-medium">
                              {item.toUpperCase()}
                            </td>
                            <td className="px-6 py-4">
                              <div className="flex items-center justify-center gap-3">
                                <button
                                  title="View Group"
                                  className="text-stone-600 hover:text-stone-900 transition-colors p-1 rounded-full hover:bg-stone-200"
                                  onClick={() => {
                                    setClickedGroup(item);
                                    setClientsVisible(true);
                                  }}
                                >
                                  <IconEye size={20} strokeWidth={2} />
                                </button>
                                <button
                                  title="Edit Group"
                                  className={`p-1 rounded-full transition-colors ${item !== "default" ? "text-teal-600 hover:text-teal-800 hover:bg-teal-50" : "text-stone-300 cursor-not-allowed"}`}
                                  onClick={() => {
                                    if (item !== "default") {
                                      setClickedGroup(item);
                                      setEditVisible(true);
                                    }
                                  }}
                                  disabled={item === "default"}
                                >
                                  <IconPencil size={20} strokeWidth={2} />
                                </button>
                                <button
                                  title="Delete Group"
                                  className={`p-1 rounded-full transition-colors ${item !== "default" ? "text-red-500 hover:text-red-700 hover:bg-red-50" : "text-stone-300 cursor-not-allowed"}`}
                                  onClick={() => {
                                    if (item !== "default") {
                                      setIsOpen(true);
                                      setClickedGroup(item);
                                    }
                                  }}
                                  disabled={item === "default"}
                                >
                                  <IconTrash size={20} strokeWidth={2} />
                                </button>
                              </div>
                            </td>
                          </tr>
                        );
                      })
                    ) : (
                      <tr>
                        <td colSpan="3" className="px-6 py-8 text-center text-stone-500 italic">
                          No groups found.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
              
              {/* Pagination Footer */}
              {totalPages > 0 && (
                <div className="flex items-center justify-between px-6 py-3 border-t border-stone-200 bg-stone-50">
                  <span className="text-sm text-stone-600">
                    Showing <span className="font-semibold text-stone-900">{(page - 1) * rowsPerPage + 1}</span> to <span className="font-semibold text-stone-900">{Math.min(page * rowsPerPage, groupKeys.length)}</span> of <span className="font-semibold text-stone-900">{groupKeys.length}</span> Entries
                  </span>
                  <div className="flex gap-1">
                    <button
                      onClick={() => setPage(p => Math.max(1, p - 1))}
                      disabled={page === 1}
                      className="p-1 rounded border border-stone-300 text-stone-600 hover:bg-stone-200 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      <IconChevronLeft size={18} />
                    </button>
                    {Array.from({ length: totalPages }, (_, i) => i + 1).map((p) => (
                      <button
                        key={p}
                        onClick={() => setPage(p)}
                        className={`w-8 h-8 rounded text-sm font-medium ${
                          page === p 
                            ? "bg-wealth-600 text-white border border-wealth-600" 
                            : "text-stone-600 border border-stone-300 hover:bg-stone-200"
                        }`}
                      >
                        {p}
                      </button>
                    ))}
                    <button
                      onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                      disabled={page === totalPages}
                      className="p-1 rounded border border-stone-300 text-stone-600 hover:bg-stone-200 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      <IconChevronRight size={18} />
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>

      </div>
    </>
  );
}

export default GroupBase;
