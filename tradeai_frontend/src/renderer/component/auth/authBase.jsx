import React, { useState } from "react";

import Login from "./login/login";
import SignUp from "./signup/signUp";
import { forgotPassword } from "@services/auth/auth.service";
import { toast } from "react-toastify";
import { EMAIL_REGEX } from "../../constant/constant";

const ForgotPassword = ({ setShow }) => {
  const [email, setEmail] = useState("");
  const [touched, setTouched] = useState(false);
  const isValid = EMAIL_REGEX.test(email);

  const handleSubmit = async () => {
    try {
      const res = await forgotPassword({ email });
      if (res?.error === false && res?.message !== "User does not exist") {
        toast.info("Please log in with the new password sent to your email");
        setShow(true);
      } else {
        toast.error(res?.message || "Something went wrong!");
      }
    } catch {
      toast.error("Something went wrong!");
    }
  };

  return (
    <div className="flex flex-col gap-4">
      <h3 className="text-lg font-semibold text-slate-900">Reset Password</h3>
      <p className="text-sm text-slate-600">Enter the email associated with your account and we'll send instructions to reset your password.</p>
      <input
        type="email"
        value={email}
        onChange={(e) => { setEmail(e.target.value); setTouched(true); }}
        placeholder="Email address"
        className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm text-slate-900 outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20"
      />
      {touched && !isValid && <p className="text-sm text-red-600 italic">Please enter a valid email</p>}
      <div className="flex items-center gap-3 mt-2">
        <button type="button" className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100" onClick={() => setShow(true)}>Back to Login</button>
        {touched && (
          <button type="button" disabled={!isValid} className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-50" onClick={handleSubmit}>Send Instructions</button>
        )}
      </div>
    </div>
  );
};

const AuthBase = () => {
  const [visible, setVisible] = useState(true);
  const [show, setShow] = useState(true);
  const [showChangePasswordModal, setShowChangePasswordModal] = useState(false);

  const closeHandler = async () => {
    setVisible(false);
  };

  return (
    <section className="relative min-h-screen flex items-center justify-center px-4 py-8 overflow-hidden">
      <div
        className="absolute inset-0 bg-slate-900/20 backdrop-blur-sm"
        aria-hidden="true"
      />
      {visible && (
        <div className="relative z-10 w-full max-w-[560px] min-h-[560px] max-h-[90vh] bg-white/95 border border-slate-200 rounded-2xl shadow-lg flex flex-col">
          <header className="border-b border-slate-200 px-6 py-4">
            <div className="inline-flex rounded-lg bg-teal-800/20 border border-teal-700 p-1">
              <button
                type="button"
                className={`min-w-[80px] rounded-md px-3 py-1.5 text-sm font-medium transition ${
                  show
                    ? "bg-teal-700 text-white shadow-sm"
                    : "text-slate-600 hover:text-slate-900"
                }`}
                onClick={() => setShow(true)}
              >
                Login
              </button>
              <button
                type="button"
                className={`min-w-[80px] rounded-md px-3 py-1.5 text-sm font-medium transition ${
                  !show
                    ? "bg-teal-700 text-white shadow-sm"
                    : "text-slate-600 hover:text-slate-900"
                }`}
                onClick={() => setShow(false)}
              >
                Signup
              </button>
            </div>
          </header>

          <main className="flex-1 overflow-y-auto px-6 py-6">
            {show && !showChangePasswordModal ? (
              <Login setShowChangePasswordModal={setShowChangePasswordModal} />
            ) : !show && !showChangePasswordModal ? (
              <SignUp setShow={setShow} show={show} />
            ) : showChangePasswordModal ? (
              <ForgotPassword setShow={setShow} />
            ) : null}
          </main>
        </div>
      )}
    </section>
  );
};

export default AuthBase;

