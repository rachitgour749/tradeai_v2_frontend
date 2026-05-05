import React, { useEffect, useState } from "react";
import Image from "next/image";
import { getClientData } from "@services/transactions/transactions.service";
import { useGlobalContext } from "../../context/GlobalContext";
import { IsValidEmail, phonePattern } from "../../constant/constant";

const formData = [
  {
    id: 121,
    label: "Name",
    placeholder: "Enter name",
    type: "text",
    field: "fullName",
  },
  {
    id: 122,
    label: "Email",
    placeholder: "Enter email",
    type: "email",
    field: "email",
  },
  {
    id: 123,
    label: "Phone",
    placeholder: "Enter phone no.",
    type: "number",
    field: "phone",
  },
];

const initialState = {
  fullName: "",
  email: "",
  phone: "",
};

function SubscriptionScreenModal({ toggle, setToggle }) {
  const [clientForm, setClientForm] = useState(initialState);
  const [error, setError] = useState("");

  const { loginClientUserData, setLoginClientUserData } = useGlobalContext();

  const updateClientForm = (data) => {
    setClientForm({
      fullName: `${data?.first_name} ${data?.last_name}`,
      email: data?.email_id,
      phone: data?.phone,
    });
  };

  const closeHandler = (data) => {
    setToggle(false);
    updateClientForm(data);
    setError("");
  };

  const handleInputChange = (field, value) => {
    setClientForm((prevForm) => ({
      ...prevForm,
      [field]: value,
    }));
  };

  const SubmitHandler = () => {
    const isValidEmail = IsValidEmail(clientForm.email);

    if (!isValidEmail) {
      // toast.error("Please enter valid email address");
      setError("Please enter valid email address");
      return;
    }

    if (!phonePattern.test(clientForm.phone)) {
      // toast.error("Please enter valid phone number");
      setError("Please enter valid phone number");
      return;
    }
    setError("");
  };

  useEffect(() => {
    updateClientForm(loginClientUserData);
  }, [loginClientUserData]);

  useEffect(() => {
    (async () => {
      if (Object.keys(loginClientUserData).length) {
        updateClientForm(loginClientUserData);
      } else {
        const loginUserResponse = await getClientData();
        updateClientForm(loginUserResponse.data);
        setLoginClientUserData(loginUserResponse.data);
      }
    })();
  }, []);

  return (
    <div>
      {toggle && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
          <div className="membership-screen-modal flex h-[88vh] w-full max-w-[715px] flex-col overflow-hidden rounded-xl border border-red-200 bg-white shadow-xl">
            <header className={"flex-col align-center justify-center"}>
          <div
            style={{ background: "#FF00002E", padding: "10px 18px 15px 10px" }}
            className="flex-row align-center justify-between width-100 height-90px"
          >
            <Image
              style={{ margin: "0px" }}
              src={"/images/logo.svg"}
              height={60}
              width={200}
              alt="TradeAi1 logo"
            />
            <h2
              className="m-0 text-[20px] font-bold tracking-[0.4px]"
              style={{ fontFamily: "inherit" }}
            >
              TradeAi1 2024 Trial
            </h2>
          </div>
          <div
            className={"flex-row justify-start align-center width-100"}
            style={{ padding: "10px 18px 15px 10px" }}
          >
            <div style={{ width: "80px" }}>
              <Image
                style={{ margin: "0px" }}
                src={"/images/membership/timer.png"}
                height={56}
                width={56}
                alt="timer"
              />
            </div>
            <div className="flex-col justify-start align-start">
              <h2
                className="m-0 text-[20px] font-bold tracking-[0.4px]"
                style={{ fontFamily: "inherit" }}
              >
                {loginClientUserData?.subscription?.is_active
                  ? `Your ${
                      loginClientUserData?.subscription?.plan_name
                    } plan expires in ${
                      loginClientUserData?.subscription?.days_left < 2
                        ? "Today"
                        : `${loginClientUserData?.subscription?.days_left} days`
                    }.`
                  : `Your trial has expired`}
              </h2>
              {!loginClientUserData?.subscription?.is_active && (
                <p
                  style={{
                    color: "#667085",
                    fontSize: "14px",
                    fontWeight: "400",
                    letterSpacing: "0.4px",
                  }}
                >
                  You can continue to use TradeAi1 2024 by purchasing the
                  software.
                </p>
              )}
            </div>
          </div>
            </header>
            <main className="overflow-y-auto px-[10px] py-[22px]">
          <div
            style={{ margin: "0px" }}
            className="flex-row justify-start align-center"
          >
            <h2
              className="m-0 text-[20px] font-bold tracking-[0.4px]"
              style={{ fontFamily: "inherit" }}
            >
              Upgrade to a Plus membership
            </h2>
          </div>
          <p
            style={{
              color: "#667085",
              fontSize: "14px",
              fontWeight: "400",
              letterSpacing: "0.4px",
            }}
          >
            Please check these details and send a request.
          </p>
          <div
            style={{ marginBottom: "0px" }}
            className="membership-form-wrapper grid grid-cols-1 gap-3 md:grid-cols-3"
          >
            {formData.map(({ label, placeholder, type, id, field }, index) => {
              return (
                <div key={id.toString()}>
                  <label
                    className="mb-1 block text-[16px] font-medium text-[#606060]"
                    style={{ fontFamily: "inherit" }}
                  >
                    {label}
                  </label>

                  <input
                    className="form1-input width-100 rounded-[5px] border border-[#EFEFEF] bg-[#FDFDFD] px-[10px] py-2 outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20"
                    type={type}
                    placeholder={placeholder}
                    value={clientForm[field]}
                    onChange={(e) => handleInputChange(field, e.target.value)}
                  />
                </div>
              );
            })}
          </div>
          {error && <p style={{ color: "red" }}>{error}</p>}
            </main>
            <footer className="column-gap-10 flex items-center justify-end gap-3 border-t border-slate-200 px-4 py-3">
          {loginClientUserData?.subscription?.is_active && (
                <button
                  type="button"
                  className="flex-row justify-between secondary-button border-radius-8 inline-flex items-center"
              style={{
                margin: "0px",
                width: "190px",
              }}
              onClick={() => closeHandler(loginClientUserData)}
            >
              <div
                className="flex-row align-center justify-center"
                style={{ marginRight: "5px" }}
              >
                <Image
                  style={{ margin: "0px" }}
                  src={"/images/membership/clock_icon.png"}
                  height={16}
                  width={16}
                    alt="continue"
                />
              </div>
              Continue with Trial
                </button>
          )}
              <button
                type="button"
            style={{
              margin: "0px",
              width: "220px",
            }}
                className="primary-button border-radius-8 inline-flex items-center justify-center"
            onClick={SubmitHandler}
          >
            <div
              className="flex-row align-center justify-center"
              style={{ marginRight: "5px" }}
            >
              <Image
                style={{ margin: "0px" }}
                src={"/images/membership/upgrade_icon_bolt.png"}
                height={20}
                width={25}
                alt="Upgrade"
              />
            </div>
            Upgrade to Plus
              </button>
            </footer>
          </div>
        </div>
      )}
    </div>
  );
}

export default SubscriptionScreenModal;

