import React, { useState, useEffect } from "react";
import electron from "electron";
import { toast } from "react-toastify";
import { useDispatch } from "react-redux";
import { setAuthState } from "../../../redux/slice/authSlice";
const ipcRenderer = electron.ipcRenderer || false;

import { useRouter } from "next/router";
import { useGlobalContext } from "../../../context/GlobalContext";
import {
  login,
  SubscribeWebhookDetail,
} from "@services/auth/auth.service";
import ResetPassword from "./resetpassword";
import ResendEmail from "./resendEmail";
import { baseAuthURL } from "@environments/environment";
import { reconnectAllClients } from "@services/transactions/transactions.service";
import Store from "electron-store";

const store = new Store();

export default function Login(props) {
  const [toggle, setToggle] = useState(false);
  const [show, setShow] = useState(false);
  const [loader, setLoader] = useState(false);
  const [modaltoggle, setModalToggle] = useState(false); //for opening of modal
  const [rememberMe, setRememberMe] = useState(false);
  const [isHideValue, setIsHideValue] = useState(true);
  const [loginForm, setLoginForm] = useState({
    email: "",
    password: "",
  });
  const [shouldSubmit, setShouldSubmit] = useState(false);

  useEffect(() => {
    if (typeof window === "undefined") return;
    sessionStorage.removeItem("hasVisited");
    localStorage.removeItem("access_token");
  }, []);

  const { checked, setPrimaryNav, setLoginData, connectToLastClients } =
    useGlobalContext();
  //prop for signup or login panel
  const [errorMsg, setErrorMsg] = useState("");
  //pops for radio button

  const router = useRouter();
  //prop for input field
  // const inputRefName = useRef(null);
  // const inputRefPass = useRef(null);
  const payload = {
    email: loginForm.email,
  };

  const dispatch = useDispatch();

  useEffect(() => {
    if (typeof window === "undefined") return;
    const cacheEmail = localStorage.getItem("loginEmail");
    const cachePassword = localStorage.getItem("loginPassword");
    if (cacheEmail && cachePassword) {
      setRememberMe(true);
      setLoginForm({ email: cacheEmail, password: cachePassword });
      return;
    }
    const timeoutId = setTimeout(() => {
      setIsHideValue(false);
    }, 1000);
    return () => clearTimeout(timeoutId);
  }, []);

  useEffect(() => {
    if (shouldSubmit) {
      submit();
      setShouldSubmit(false); // Resetting the flag
    }
  }, [shouldSubmit]);

  const submit = async () => {
    //const dispatch = useDispatch();
    try {
      setLoader(true);
      let error = {};
      if (
        loginForm.email?.trim().length === 0 ||
        loginForm.password?.trim().length === 0
      ) {
        error = "Please fill email or password field first!!";
        setErrorMsg(error);
        setLoader(false);
      } else {
        const Loginpayload = {
          email: loginForm.email,
          password: loginForm.password,
        };
        const res = await login(Loginpayload);
        localStorage.setItem("createdBy", res?.data?.first_name);
        localStorage.setItem("modifyBy", res?.data?.last_name);
        localStorage.setItem("user_id", res?.data?.user_id);
        if (rememberMe) {
          localStorage.setItem("loginEmail", loginForm.email);
          localStorage.setItem("loginPassword", loginForm.password);
        } else {
          localStorage.removeItem("loginEmail");
          localStorage.removeItem("loginPassword");
        }

        if (res?.status !== "success") {
          setLoader(false);
          setErrorMsg(res?.message);
        } else if (res.data.is_verified !== true) {
          setLoader(false);
          setErrorMsg("Please verify your email first");
          setShow(true);
        } else {
          setLoader(true);
          const resData = {};
          resData["status"] = res.status;
          resData["token"] = res.token;
          resData["is_verified"] = res.data.is_verified;
          resData["firstname"] = res.data.first_name;
          resData["lastname"] = res.data.last_name;
          resData["address"] = res.data.address;
          resData["email"] = res.data.email_id;
          resData["phone"] = res.data.phone;
          resData["profile_pic"] = res.data.profile_pic;
          resData["is_sub_broker"] = res.data?.is_sub_broker;
          resData["user_id"] = res.data?.user_id;
          resData["change_password"] = res.data?.change_password;
          resData["allowed_clients"] = res.data?.allowed_clients;
          const store = new Store();
          store.set("logedInUserData", resData);

          setLoginData(resData); //setting gloabl variable for login data
          window.localStorage.setItem("IsOnline", "YES");
          dispatch(setAuthState(true));
          let getAllUploadedClientRes = null;
          try {
            getAllUploadedClientRes = await reconnectAllClients();
            console.log("Login: Client data fetched for navigation.");
          } catch (error) {
            console.log("error", error);
          }
          router.push(
            `/${getAllUploadedClientRes && getAllUploadedClientRes?.rows?.length
              ? "equity"
              : "admin"
            }`
          );
        }
        if (res?.data?.user_id) {
          const resDetail = await SubscribeWebhookDetail(
            baseAuthURL,
            res?.data?.user_id
          );
          return resDetail;
        }
      }
    } catch (error) {
      console.log(error);
      toast.error(error.message);
    }
    setIsHideValue(false);
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setLoginForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleKeyPress = (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      setShouldSubmit(true);
    }
  };

  useEffect(() => {
    document.addEventListener("keypress", handleKeyPress);

    return () => {
      document.removeEventListener("keypress", handleKeyPress);
    };
  }, []); // Ensure that this effect runs only once

  useEffect(() => {
    if (typeof window === "undefined") return;
    const records = localStorage.getItem("records_limit");
    if (!records) localStorage.setItem("records_limit", 30);
  }, []);

  //to set primary nav when checkbox is clicked
  useEffect(() => {
    if (checked == "TradeTez") {
      setPrimaryNav([
        {
          name: "Admin",
          path: "/admin",
          icon: "admin.svg",
          isVisible: true,
        },
        {
          name: "Dashboard",
          path: "/equity",
          icon: "dashboard.png",
          isVisible: true,
        },
      ]);
    } else {
      setPrimaryNav([
        {
          name: "Dashboard",
          path: "/equity",
          icon: "dashboard.png",
          isVisible: true,
        },
      ]);
    }
  }, [checked]);

  return (
    <>
      <div>
        <div className="text-center text-[25px] font-bold">
          Welcome to <span className="text-teal-800">TradeAI1</span>
        </div>
      </div>

      <div className="p-2">
        <label className="block text-sm font-medium text-slate-700">Email</label>
        <input
          name="email"
          type="email"
          value={loginForm.email}
          className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20 mt-[2px] mb-2"
          placeholder="Email"
          onChange={handleInputChange}
        />
        <label className="block text-sm font-medium text-slate-700">
          Password
        </label>
        <input
          name="password"
          type={isHideValue ? "password" : "text"}
          value={loginForm.password}
          className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20 mt-[2px] mb-2"
          placeholder="Password"
          onChange={handleInputChange}
        />

        <div className="flex items-center justify-between gap-3">
          <div className="text-sm font-medium text-teal-700">
            <ResetPassword toggle={toggle} setToggle={setToggle} />
          </div>

          <button
            onClick={submit}
            type="button"
            className="inline-flex min-w-[110px] items-center justify-center rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-70"
            disabled={loader}
          >
            {loader ? (
              <span className="inline-flex items-center gap-2">
                <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                Logging in...
              </span>
            ) : (
              "Login"
            )}
          </button>
        </div>

        {show && (
          <ResendEmail
            open={modaltoggle}
            setOpen={setModalToggle}
            payload={payload}
          />
        )}

        <label className="inline-flex items-center gap-2 mt-[-60px] text-sm font-medium text-slate-700">
          <input
            type="checkbox"
            checked={rememberMe}
            onChange={() => setRememberMe((prev) => !prev)}
            className="h-4 w-4 rounded border-slate-300 text-teal-700 focus:ring-teal-700"
          />
          Remember Me
        </label>
      </div>
      <div className="px-6 pb-6 pt-2">
        {errorMsg ? <span className="text-sm text-red-600">{errorMsg}</span> : ""}
      </div>
    </>
  );
}

