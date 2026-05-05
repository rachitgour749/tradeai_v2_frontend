import React, { useEffect, useMemo, useState } from "react";
import { toast } from "react-toastify";
import { useGlobalContext } from "../../../context/GlobalContext";
import { updateDetails } from "@services/auth/auth.service";
import { IconEdit, IconCheck, IconLock } from "@tabler/icons-react";
import { ShieldUser } from "lucide-react";

function ProfileBase() {
  const { loginData, setLoginData } = useGlobalContext();

  // Setting Edit/Save Edits State
  const [active, setActive] = useState(false);
  const [formData, setFormData] = useState({
    first_name: "",
    last_name: "",
    email: "",
    phone: "",
    password: "",
    confirm_password: "",
  });

  useEffect(() => {
    if (loginData) {
      setFormData((prev) => ({
        ...prev,
        first_name: loginData?.firstname || "",
        last_name: loginData?.lastname || "",
        email: loginData?.email || "",
        phone: loginData?.phone || "",
      }));
    }
  }, [loginData]);

  const displayName = useMemo(() => {
    if (!loginData?.firstname && !loginData?.lastname) return "Admin User";
    const first = loginData?.firstname
      ? loginData.firstname[0].toUpperCase() + loginData.firstname.slice(1)
      : "";
    const last = loginData?.lastname
      ? loginData.lastname[0].toUpperCase() + loginData.lastname.slice(1)
      : "";
    return `${first} ${last}`.trim();
  }, [loginData]);

  const togglehandler = () => {
    setActive(true);
  };

  const handleCancel = () => {
    setFormData((prev) => ({
      ...prev,
      first_name: loginData?.firstname || "",
      last_name: loginData?.lastname || "",
      email: loginData?.email || "",
      phone: loginData?.phone || "",
      password: "",
      confirm_password: "",
    }));
    setActive(false);
  };

  const handleInputChange = (event) => {
    const { name, value } = event.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleClick = async () => {
    if (!active) return;

    if (
      formData.password &&
      formData.password !== formData.confirm_password
    ) {
      toast.error("Password and confirm password must match.");
      return;
    }

    const updatedFields = {};
    if (formData.first_name?.trim()) updatedFields.first_name = formData.first_name;
    if (formData.last_name?.trim()) updatedFields.last_name = formData.last_name;
    if (formData.phone?.trim()) updatedFields.phone = formData.phone;
    if (formData.password?.trim()) updatedFields.password = formData.password;

    if (Object.keys(updatedFields).length > 0) {
      const res = await updateDetails(updatedFields);
      if (res?.status === "success" || res?.message?.toLowerCase().includes("success")) {
        toast.success(res?.message || "Profile updated successfully");
        setLoginData({
          ...loginData,
          firstname: res.data?.first_name || formData.first_name,
          lastname: res.data?.last_name || formData.last_name,
          email: res.data?.email_id || formData.email,
          phone: res.data?.phone || formData.phone,
        });
      }
    }

    setFormData((prev) => ({
      ...prev,
      password: "",
      confirm_password: "",
    }));
    setActive(false);
  };

  return (
    <div className="w-full h-full pb-8">
      <div className="mx-auto w-full max-w-5xl rounded-xl bg-white shadow-[0_2px_12px_rgba(0,0,0,0.06)] border border-stone-200 overflow-hidden">
        {/* Profile Header Banner */}
        <div className="bg-gradient-to-r from-wealth-800 to-wealth-900 px-4 py-1 items-center relative">
          <div className="flex justify-between p-2 items-center">
            <div className="flex items-center gap-3 ">
              <ShieldUser size={50} className="text-white " />
              <div>
                <h2 className="text-2xl font-bold text-white tracking-tight">{displayName}</h2>
                <div className="text-wealth-100 flex items-center justify-center text-[13px] gap-2">
                  <span className="text-white">
                    ID: {loginData?.user_id || "N/A"}
                  </span>
                  <span className="text-white">
                    {loginData?.is_sub_broker ? "Sub Broker" : "Admin"}
                  </span>
                </div>
              </div>
            </div>
            <div className="">
              {active ? (
                <div className="flex gap-3">
                  <button
                    type="button"
                    className="flex items-center gap-2 rounded-[6px] bg-red-500/40 backdrop-blur-md  px-4 py-1.5 text-sm font-semibold text-white shadow-sm transition-all hover:bg-red-600/90 active:scale-95"
                    onClick={handleCancel}
                  >
                    Cancel
                  </button>
                  <button
                    type="button"
                    className="flex items-center gap-2 rounded-[6px] bg-green-500/60 px-4 py-1.5 text-sm font-semibold text-white shadow-md transition-all hover:bg-green-600 hover:shadow-lg active:scale-95"
                    onClick={handleClick}
                  >
                    <IconCheck size={18} strokeWidth={2.5} />
                    Save Changes
                  </button>
                </div>
              ) : (
                <button
                  type="button"
                  className="flex items-center gap-2 rounded-[6px] bg-white/20 backdrop-blur-md border border-white/30 px-2 py-1.5 text-sm font-semibold text-white shadow-sm transition-all hover:bg-white/30 active:scale-95"
                  onClick={togglehandler}
                >
                  <IconEdit size={18} strokeWidth={2} />
                  Edit Profile
                </button>
              )}
            </div>
          </div>
        </div>

        <div className="p-8">
          <div className="mb-8">
            <h3 className="text-lg font-semibold text-stone-800 border-b border-stone-100 pb-3 mb-6">
              Personal Information
            </h3>
            <div className="grid grid-cols-1 gap-x-8 gap-y-6 md:grid-cols-2">
              <label className="flex flex-col gap-1.5">
                <span className="text-sm font-medium text-stone-500 uppercase tracking-wider text-[11px]">First Name</span>
                <input
                  className={`rounded-lg border px-4 py-2.5 text-sm font-medium outline-none transition-all ${active
                      ? "border-stone-300 bg-white text-stone-800 focus:border-wealth-600 focus:ring-2 focus:ring-wealth-600/20 shadow-sm"
                      : "border-transparent bg-stone-50 text-stone-700 cursor-default"
                    }`}
                  disabled={!active}
                  name="first_name"
                  value={formData.first_name}
                  onChange={handleInputChange}
                  placeholder={!active && !formData.first_name ? "-" : "Enter first name"}
                />
              </label>

              <label className="flex flex-col gap-1.5">
                <span className="text-sm font-medium text-stone-500 uppercase tracking-wider text-[11px]">Last Name</span>
                <input
                  className={`rounded-lg border px-4 py-2.5 text-sm font-medium outline-none transition-all ${active
                      ? "border-stone-300 bg-white text-stone-800 focus:border-wealth-600 focus:ring-2 focus:ring-wealth-600/20 shadow-sm"
                      : "border-transparent bg-stone-50 text-stone-700 cursor-default"
                    }`}
                  disabled={!active}
                  name="last_name"
                  value={formData.last_name}
                  onChange={handleInputChange}
                  placeholder={!active && !formData.last_name ? "-" : "Enter last name"}
                />
              </label>

              <label className="flex flex-col gap-1.5">
                <span className="text-sm font-medium text-stone-500 uppercase tracking-wider text-[11px]">Email Address</span>
                <input
                  className="rounded-lg border border-transparent bg-stone-50 px-4 py-2.5 text-sm font-medium text-stone-700 outline-none cursor-not-allowed opacity-80"
                  disabled
                  name="email"
                  value={formData.email}
                  onChange={handleInputChange}
                  title="Email cannot be changed"
                  placeholder={!formData.email ? "-" : ""}
                />
              </label>

              <label className="flex flex-col gap-1.5">
                <span className="text-sm font-medium text-stone-500 uppercase tracking-wider text-[11px]">Phone Number</span>
                <input
                  className={`rounded-lg border px-4 py-2.5 text-sm font-medium outline-none transition-all ${active
                      ? "border-stone-300 bg-white text-stone-800 focus:border-wealth-600 focus:ring-2 focus:ring-wealth-600/20 shadow-sm"
                      : "border-transparent bg-stone-50 text-stone-700 cursor-default"
                    }`}
                  disabled={!active}
                  name="phone"
                  value={formData.phone}
                  onChange={handleInputChange}
                  placeholder={!active && !formData.phone ? "-" : "Enter phone number"}
                />
              </label>
            </div>
          </div>

          <div className={`transition-all duration-300 overflow-hidden ${active ? "max-h-96 opacity-100 mt-8" : "max-h-0 opacity-0"}`}>
            <h3 className="text-lg font-semibold text-stone-800 border-b border-stone-100 pb-3 mb-6 flex items-center gap-2">
              <IconLock size={18} className="text-stone-400" />
              Security Settings
            </h3>
            <div className="grid grid-cols-1 gap-x-8 gap-y-6 md:grid-cols-2">
              <label className="flex flex-col gap-1.5">
                <span className="text-sm font-medium text-stone-500 uppercase tracking-wider text-[11px]">New Password</span>
                <input
                  type="password"
                  className="rounded-lg border border-stone-300 bg-white px-4 py-2.5 text-sm font-medium text-stone-800 outline-none transition-all focus:border-wealth-600 focus:outline-none shadow-sm"
                  disabled={!active}
                  name="password"
                  value={formData.password}
                  onChange={handleInputChange}
                  placeholder="Leave blank to keep current"
                />
              </label>

              <label className="flex flex-col gap-1.5">
                <span className="text-sm font-medium text-stone-500 uppercase tracking-wider text-[11px]">Confirm New Password</span>
                <input
                  type="password"
                  className="rounded-lg border border-stone-300 bg-white px-4 py-2.5 text-sm font-medium text-stone-800 outline-none transition-all focus:border-wealth-600 focus:outline-none shadow-sm"
                  disabled={!active}
                  name="confirm_password"
                  value={formData.confirm_password}
                  onChange={handleInputChange}
                  placeholder="Re-enter new password"
                />
              </label>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ProfileBase;
