import React, { useState, useEffect } from "react";
import { 
  getDealers, 
  deleteDealers 
} from "@services/auth/auth.service";
import { 
  IconTrash, 
  IconPencil, 
  IconUserPlus, 
  IconRefresh 
} from "@tabler/icons-react";
import { toast } from "react-toastify";
import SignUp from "../../auth/signup/signUp";
import CommonConfirmationModal from "../../common/CommonConfirmationModal";
import FullPageLoader from "../../common/FullPageLoader";

const DealersBase = () => {
  const [dealers, setDealers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [selectedDealer, setSelectedDealer] = useState(null);

  const fetchDealers = async () => {
    setLoading(true);
    try {
      const res = await getDealers();
      if (res && Array.isArray(res)) {
        setDealers(res);
      } else {
        setDealers([]);
      }
    } catch (error) {
      console.error("Error fetching dealers:", error);
      toast.error("Failed to load dealers");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDealers();
  }, []);

  const handleDeleteDealer = async () => {
    if (!selectedDealer) return;
    setLoading(true);
    try {
      const res = await deleteDealers(selectedDealer.user_id);
      if (res?.status === "success") {
        toast.success("Dealer deleted successfully");
        fetchDealers();
      } else {
        toast.error(res?.message || "Failed to delete dealer");
      }
    } catch (error) {
      console.error("Error deleting dealer:", error);
      toast.error("Something went wrong");
    } finally {
      setLoading(false);
      setIsDeleteModalOpen(false);
    }
  };

  return (
    <div className="w-full h-full p-4 flex flex-col gap-4">
      <FullPageLoader show={loading} />
      
      <div className="flex justify-between items-center bg-white p-4 rounded-lg border border-stone-200 shadow-sm">
        <div>
          <h2 className="text-xl font-bold text-stone-800">Dealers Management</h2>
          <p className="text-sm text-stone-500">View and manage your dealers</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={fetchDealers}
            className="p-2 text-stone-600 hover:bg-stone-100 rounded-md transition-colors"
            title="Refresh List"
          >
            <IconRefresh size={20} />
          </button>
          <button
            onClick={() => setIsAddModalOpen(true)}
            className="flex items-center gap-2 bg-wealth-800 hover:bg-wealth-900 text-white px-4 py-2 rounded-md transition-all font-medium shadow-sm active:scale-95"
          >
            <IconUserPlus size={18} />
            <span>Add New Dealer</span>
          </button>
        </div>
      </div>

      <div className="flex-1 bg-white rounded-lg border border-stone-200 shadow-sm overflow-hidden flex flex-col">
        <div className="overflow-x-auto flex-1">
          <table className="w-full text-sm text-left text-stone-600">
            <thead className="text-xs text-stone-700 uppercase bg-stone-50 border-b border-stone-200 sticky top-0 z-10">
              <tr>
                <th className="px-6 py-4 font-bold">Dealer Name</th>
                <th className="px-6 py-4 font-bold">Email Address</th>
                <th className="px-6 py-4 font-bold">Phone Number</th>
                <th className="px-6 py-4 font-bold text-center">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-stone-100">
              {dealers.length > 0 ? (
                dealers.map((dealer) => (
                  <tr key={dealer.user_id} className="hover:bg-stone-50/50 transition-colors">
                    <td className="px-6 py-4 font-medium text-stone-900">
                      {dealer.firstname} {dealer.lastname}
                    </td>
                    <td className="px-6 py-4 text-stone-600">{dealer.email}</td>
                    <td className="px-6 py-4 text-stone-600">{dealer.phone || "N/A"}</td>
                    <td className="px-6 py-4">
                      <div className="flex items-center justify-center gap-2">
                        {/* Edit not fully implemented in service yet, but UI ready */}
                        {/* <button 
                          className="p-1.5 text-teal-600 hover:bg-teal-50 rounded-full transition-colors"
                          title="Edit Dealer"
                        >
                          <IconPencil size={18} />
                        </button> */}
                        <button 
                          onClick={() => {
                            setSelectedDealer(dealer);
                            setIsDeleteModalOpen(true);
                          }}
                          className="p-1.5 text-red-500 hover:bg-red-50 rounded-full transition-colors"
                          title="Delete Dealer"
                        >
                          <IconTrash size={18} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="4" className="px-6 py-12 text-center text-stone-400 italic">
                    {loading ? "Loading dealers..." : "No dealers found. Add one to get started."}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Dealer Modal */}
      {isAddModalOpen && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-stone-900/40 backdrop-blur-sm p-4">
          <div className="bg-white w-full max-w-2xl rounded-2xl shadow-2xl overflow-hidden animate-in fade-in zoom-in duration-200">
            <div className="p-4 border-b border-stone-100 flex justify-between items-center bg-stone-50">
              <h3 className="font-bold text-stone-800">Create New Dealer</h3>
              <button 
                onClick={() => setIsAddModalOpen(false)}
                className="text-stone-400 hover:text-stone-600 transition-colors"
              >
                &times;
              </button>
            </div>
            <div className="p-6 max-h-[80vh] overflow-auto">
              <SignUp 
                title="Create New Dealer" 
                formType="create-user" 
                close={() => {
                  setIsAddModalOpen(false);
                  fetchDealers();
                }}
              />
            </div>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      <CommonConfirmationModal
        isOpen={isDeleteModalOpen}
        title="Delete Dealer"
        message={`Are you sure you want to delete dealer "${selectedDealer?.firstname} ${selectedDealer?.lastname}"? This action cannot be undone.`}
        handleClose={() => setIsDeleteModalOpen(false)}
        handleConfirm={handleDeleteDealer}
      />
    </div>
  );
};

export default DealersBase;
