import React, { useState } from "react";
import { useRouter } from "next/router";
import Image from "next/image";
import SubscriptionScreenModal from "../component/mainView/SubscriptionScreenModal";
import { UserRound, LogOut, CreditCard, User } from "lucide-react";
import { useGlobalContext } from "../context/GlobalContext";

function ProfileEditor({ loginData, loginClientUserData }) {
  const [isActive, setIsActive] = useState(false);
  const [isHover, setIsHover] = useState(0);
  const [isExpiredPlanScreen, setIsExpiredPlanScreen] = useState(false);

  return (
    <div className="position-relative">
      <button
        type="button"
        className="flex justify-center items-center rounded-full bg-wealth-700/20 border-2 border-[#cca87f] p-1.5"
        onClick={() => setIsActive((prev) => !prev)}
      >
        <UserRound className="text-[#cca87f] " size={16} />
      </button>
      <SubscriptionScreenModal
        toggle={isExpiredPlanScreen}
        setToggle={setIsExpiredPlanScreen}
      />
      {isActive && (
        <DropdownWrapper
          setIsActive={setIsActive}
          loginData={loginData}
          loginClientUserData={loginClientUserData}
          setIsExpiredPlanScreen={setIsExpiredPlanScreen}
          setIsHover={setIsHover}
          isHover={isHover}
        />
      )}
    </div>
  );
}

export default ProfileEditor;

function DropdownWrapper({
  loginData,
  setIsActive,
  loginClientUserData,
  setIsExpiredPlanScreen,
  setIsHover,
  isHover,
}) {
  const router = useRouter();
  const { logout } = useGlobalContext();

  const navigationHandler = (route) => {
    setIsActive(false);
    router.push(`/${route}`);
  };

  return (
    <div className="fixed inset-0 z-40" onClick={() => setIsActive(false)}>
      <div 
        className="absolute top-[80px] right-[16px] w-[300px] bg-white rounded-xl shadow-xl border border-stone-300 overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Compact Header */}
        <div className="p-4 flex items-center gap-3 border-b border-stone-50">
          <div className="w-10 h-10 rounded-full bg-wealth-50 flex items-center justify-center border border-stone-100 overflow-hidden flex-shrink-0">
            <Image
              src={"/images/profileEditor/Avatar.png"}
              width={40}
              height={40}
              alt="user avatar"
              className="object-cover"
            />
          </div>
          <div className="flex flex-col min-w-0">
            <div className="text-[15px] font-bold text-stone-900 truncate">
              {`${loginData?.firstname || ""} ${loginData?.lastname || ""}`.trim() || "User"}
            </div>
            <div className="text-[11px] font-medium text-stone-500 uppercase tracking-tighter">
              ID: {loginData.user_id || ""} • {loginData?.is_sub_broker ? "Sub-B" : "Dealer"}
            </div>
          </div>
        </div>

        {/* Minimal Plan Info */}
        <div className="px-4 py-3 bg-stone-50/50">
          <div className="flex items-center justify-between text-[13px] mb-1.5">
            <span className="text-stone-500 font-medium">Current Plan</span>
            <span className="font-bold text-teal-700">{loginClientUserData?.subscription?.plan_name || "Trial"}</span>
          </div>
          <div className="text-[13px] text-stone-500 flex items-center gap-1.5">
            <span>Expires in </span>
            <span className="font-semibold text-red-700">
              {loginClientUserData?.subscription?.days_left || 0} days
            </span>
          </div>
        </div>

        {/* Clean Actions */}
        <div className="p-1.5">
          <button
            type="button"
            className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-stone-600 hover:bg-stone-50 transition-colors text-sm font-medium"
            onClick={() => {
              setIsActive(false);
              router.push({ pathname: `/admin`, query: { state: `userInfo` } });
            }}
          >
            <User size={15} className="text-stone-400" />
            Account Settings
          </button>

          <button
            type="button"
            className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-rose-600 hover:bg-rose-50 transition-colors text-sm font-bold"
            onClick={(e) => {
              e.stopPropagation();
              logout();
            }}
          >
            <LogOut size={15} className="text-rose-400" />
            Log Out
          </button>
        </div>
      </div>
    </div>
  );
}

