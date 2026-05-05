import React, { useState } from "react";
import EmailChecker from "./emailchecker";
import { forgotPassword } from "@services/auth/auth.service";
import { toast } from "react-toastify";
import { EMAIL_REGEX } from "../../../constant/constant";
function ResetPassword(props) {
  const [touched, setIsTouched] = useState(false);
  const [open, setOpen] = useState(false); //props for email checker component (modal functioning)
  const [isValid, setIsValid] = useState(false); // using it for validation in this component (in future we have to transform it in independently)
  const [email, setEmail] = useState(""); // use to handle the values in input field
  // const emailref = useRef("");

  //used to open other prompt for email checker component (binding)
  const emailCheckHandler = async () => {
    const res = await forgotPassword({ email: email });

    if (
      res?.error === false &&
      res !== null &&
      res?.message !== "User does not exist"
    ) {
      // window.alert("Please log in with the new password sent to your email");
      toast.info("Please log in with the new password sent to your email");
      setOpen(true);
    } else {
      // window.alert(res?.message + ". Please enter correct email!");
      toast.error("Something went wrong!");
    }
  };

  //validation of email funciton
  function IsValidEmail(email) {
    // return email.includes("@") && email.includes(".");
    let validateEmail = EMAIL_REGEX.test(email);
    return validateEmail;
  }
  //alert handler for user
  const alertHandler = (e) => {
    //  const fieldValue = document.getElementById("inputField");
    //
    const newEmail = e.target.value;
    setEmail(newEmail);
    setIsValid(IsValidEmail(newEmail));
    setIsTouched(true);
  };

  //open of model handler
  const handler = async () => {
    props.setToggle(true);
  };

  //close of modal handler
  const toggleClosehandler = () => {
    props.setToggle(false);
    setIsTouched(false);
    setEmail("");
    //
  };

  return (
    <>
      <button
        type="button"
        className="text-teal-700 font-bold hover:text-teal-800"
        onClick={handler}
      >
        Forgot password
      </button>
      {props.toggle && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/30 backdrop-blur-sm px-4"
          role="dialog"
          aria-modal="true"
          aria-label="reset password"
        >
          <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-xl">
            <div className="mb-4">
              <h2 className="text-xl font-semibold text-slate-900">
                Reset Password
              </h2>
              <p className="mt-2 text-sm text-slate-600">
                Enter email associated with your account and we&apos;ll send an
                email with instructions to reset your password.
              </p>
            </div>

            <div className="space-y-2">
              <input
                type="email"
                value={email}
                onChange={alertHandler}
                placeholder="Email address"
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm text-slate-900 outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20"
              />
              <p
                className={`text-sm ${
                  isValid ? "text-green-600 not-italic" : "text-red-600 italic"
                }`}
              >
              {touched && !isValid && "please enter correct email id"}
              </p>
            </div>

            <div className="mt-6 flex items-center justify-between">
              <button
                type="button"
                className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
                onClick={toggleClosehandler}
              >
                Back
              </button>
              {touched && (
                <button
                  type="button"
                  disabled={!isValid}
                  className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-50"
                  onClick={emailCheckHandler}
                >
                  Send Instructions
                </button>
              )}
            </div>
          </div>
        </div>
      )}
      <EmailChecker
        open={open}
        emailCheckHandler={emailCheckHandler}
        setOpen={setOpen}
        setToggle={props.setToggle}
        email={email}
      />
    </>
  );
}
export default ResetPassword;

