import React, { useState, useEffect } from "react";
import { useGlobalContext } from "../../../context/GlobalContext";
import LoadingModal from "../LoadingModal";
import { signup } from "@services/auth/auth.service";

const SignUp = (props) => {
  const { loginData } = useGlobalContext();
  const [formErrors, setFormErrors] = useState({});
  const [formData, setFormData] = useState({
    firstName: "",
    lastName: "",
    email: "",
    phone: "",
    password: "",
    confirmPassword: "",
    is_sub_broker: true,
  });
  const [isShowFormErrors, setIsShowFormErrors] = useState(false);
  const [errors, setErrors] = useState({
    email: "",
    password: "",
    confirmPassword: "",
    phone: "",
  });
  const [actionConfirmation, setActionConfirmation] = useState(false);
  const [toggle, setToggle] = useState(false); // for opening of modal
  const [confirmTouched, setConfirmTouched] = useState(false); // user touched the confirm pasword field or not

  const validateEmail = (email) => {
    // Basic email validation
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
  };

  const validatePhone = (phone) => {
    // Basic phone number validation (numeric and length <= 10)
    return /^\d{10}$/.test(phone);
  };

  const validatePassword = (password) => {
    // Password validation (length > 0 and match with confirmPassword)
    const regex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$/;
    const result = regex.test(password);

    return result;
  };

  useEffect(() => {
    // Check for email validity on each keystroke
    if (formData.email.length > 0) {
      if (!validateEmail(formData.email)) {
        setErrors((prevErrors) => ({
          ...prevErrors,
          email: "Please enter a valid email address",
        }));
      } else {
        setErrors((prevErrors) => ({ ...prevErrors, email: "" }));
      }
    }

    // Check for phone number validity on each keystroke
    if (formData.phone.length > 0) {
      if (!validatePhone(formData.phone)) {
        setErrors((prevErrors) => ({
          ...prevErrors,
          phone: "Please enter a valid phone number (numeric, max 10 digits)",
        }));
      } else {
        setErrors((prevErrors) => ({ ...prevErrors, phone: "" }));
      }
    }

    // Check for password validity on each keystroke
    if (formData.password.length > 0) {
      let flag = validatePassword(formData.password);
      if (flag !== true) {
        setErrors((prevErrors) => ({
          ...prevErrors,
          password:
            "Password must be at least 8 characters, contain one uppercase, one lowercase, and one numeric character",
        }));
      } else {
        setErrors((prevErrors) => ({
          ...prevErrors,
          password: "",
        }));
      }
    } else {
      if (formData.password.length >= 8) {
        let flag = validatePassword(formData.password);
        if (flag !== true) {
          setErrors((prevErrors) => ({
            ...prevErrors,
            password:
              "Password must be at least 8 characters, contain one uppercase, one lowercase, and one numeric character",
          }));
        } else {
          setErrors((prevErrors) => ({
            ...prevErrors,
            password: "",
          }));
        }
      }
    }

    if (confirmTouched === true) {
      let flag = validatePassword(formData.password);
      if (flag !== true) {
        setErrors((prevErrors) => ({
          ...prevErrors,
          password:
            "Password must be at least 8 characters, contain one uppercase, one lowercase, and one numeric character",
        }));
      } else if (formData.password !== formData.confirmPassword) {
        setErrors((prevErrors) => ({
          ...prevErrors,
          confirmPassword: "Password does not match ",
        }));
      } else {
        setErrors((prevErrors) => ({
          ...prevErrors,
          password: "",
          confirmPassword: "",
        }));
      }
    }
  }, [formData]);

  const handleChange = (e, field) => {
    // Update the form data when the user types
    e.preventDefault();

    const value = e.target.value;
    setFormData((prevData) => ({ ...prevData, [field]: value }));
  };

  const submit = async () => {
    setIsShowFormErrors(true);
    const errors = {};
    if (
      formData.firstName === "" ||
      formData.lastName === "" ||
      formData.email === "" ||
      formData.password === "" ||
      formData.confirmPassword === ""
    ) {
      errors.message = "Please fill all (*) marked fields first";
    } else {
      if (!validateEmail(formData.email)) {
        errors.email = "Please enter a valid email address";
      }

      if (!validatePhone(formData.phone)) {
        errors.phone =
          "Please enter a valid phone number (numeric, max 10 digits)";
      }

      if (!validatePassword(formData.password)) {
        errors.password =
          "Password must be at least 8 characters, contain one uppercase, one lowercase, and one numeric character";
      }

      if (formData.password !== formData.confirmPassword) {
        errors.ConfirmPassword = "Password and confirm Password do not match";
      }
    }
    setFormErrors(errors);

    if (Object.keys(errors).length === 0) {
      // Continue with the form submission
      const SignupPayload = {
        first_name: formData.firstName,
        last_name: formData.lastName,
        email: formData.email,
        address: "Noida",
        phone: formData.phone,
        password: formData.password,
        is_sub_broker:
          props.formType !== "create-user"
            ? formData.is_sub_broker
              ? "True"
              : "False"
            : "False",
        requestFrom:
          props.title === "Create New Dealer" ? "" : "main-app-signup-screen",
        user_id:
          props.formType === "create-user" ? loginData?.user_id : undefined,
      };

      const res = await signup(SignupPayload);

      if (res.status !== "success") {
        if (props.formType !== "create-user") {
          errors.message = `${res.message}`;
        } else {
          errors.message = `${res.message}`;
        }
      } else {
        setToggle(true);
        if (props.formType === "create-user") {
          props.close();
        }
      }
      setIsShowFormErrors(false);
      setFormErrors(errors);
      setErrors({
        email: "",
        password: "",
        phone: "",
      });
    }
  };

  return (
    <>
      <header className="px-2 pb-2 pt-1">
        <h2 className="text-[22px] font-bold text-slate-900 w-full flex justify-center">
          {!props.title ? (
            <>
              Create Account to  <span className="text-teal-700"> TradeAI1</span>
            </>
          ) : (
            props.title
          )}
        </h2>
      </header>

      <main className="px-2">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <div className="space-y-1">
            <label className="text-sm font-medium text-slate-700">
              First Name *
            </label>
            <input
              type="text"
              value={formData.firstName}
              onChange={(e) => handleChange(e, "firstName")}
              maxLength={20}
              placeholder="First name"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20"
            />
          </div>

          <div className="space-y-1">
            <label className="text-sm font-medium text-slate-700">
              Last Name *
            </label>
            <input
              type="text"
              value={formData.lastName}
              onChange={(e) => handleChange(e, "lastName")}
              maxLength={20}
              placeholder="Last name"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20"
            />
          </div>

          <div className="space-y-1">
            <label className="text-sm font-medium text-slate-700">Email *</label>
            <input
              type="email"
              value={formData.email}
              onChange={(e) => handleChange(e, "email")}
              maxLength={50}
              placeholder="Email"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20"
            />
            {isShowFormErrors && (formData.email.length === 0 || errors.email) && (
              <p className="text-sm text-red-600">{errors.email}</p>
            )}
          </div>

          <div className="space-y-1">
            <label className="text-sm font-medium text-slate-700">
              Phone No *
            </label>
            <input
              type="text"
              inputMode="numeric"
              value={formData.phone}
              onChange={(e) => handleChange(e, "phone")}
              onKeyDown={(e) => {
                if (e.key === "e" || e.key === "E" || e.key === ".") {
                  e.preventDefault();
                }
              }}
              maxLength={10}
              placeholder="Phone No"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20"
            />
            {isShowFormErrors &&
              (formData.phone.length === 0 ||
                formData.phone.length > 10 ||
                errors.phone) && <p className="text-sm text-red-600">{errors.phone}</p>}
          </div>

          <div className="space-y-1">
            <label className="text-sm font-medium text-slate-700">
              Password *
            </label>
            <input
              type="password"
              value={formData.password}
              onChange={(e) => handleChange(e, "password")}
              maxLength={20}
              placeholder="Password"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20"
            />
          </div>

          <div className="space-y-1">
            <label className="text-sm font-medium text-slate-700">
              Confirm Password *
            </label>
            <input
              type="password"
              value={formData.confirmPassword}
              onChange={(e) => {
                handleChange(e, "confirmPassword");
                setConfirmTouched(true);
              }}
              maxLength={20}
              placeholder="Confirm Password"
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20"
            />
          </div>
        </div>

        {props.formType !== "create-user" ? (
          <label className="mt-4 inline-flex items-start gap-2 text-sm text-slate-700">
            <input
              type="checkbox"
              checked={formData.is_sub_broker}
              onChange={(e) => {
                setFormData({ ...formData, is_sub_broker: e.target.checked });
              }}
              className="mt-0.5 h-4 w-4 rounded border-slate-300 text-teal-700 focus:ring-teal-700"
            />
            SubBroker (check the box if you want to signup as a SubBroker)
          </label>
        ) : null}

        {isShowFormErrors &&
          (errors.password ? (
            <p className="mt-3 text-sm text-red-600">{errors.password}</p>
          ) : (
            <p className="mt-3 text-sm text-red-600">{errors.confirmPassword}</p>
          ))}

        <p className="mt-3 text-sm text-slate-600">
          All fields marked with an asterisk ( * ) are mandatory.
        </p>
        {formErrors ? (
          <p className="mt-1 text-sm text-red-600">{formErrors.message}</p>
        ) : null}
      </main>

      <footer className="flex items-center justify-end gap-3 px-2 pb-2 pt-5">
        {props.formType === "create-user" ? (
          <button
            type="button"
            className="rounded-md border border-red-300 px-4 py-2 text-sm font-medium text-red-700 hover:bg-red-50"
            onClick={() => setActionConfirmation(true)}
          >
            Cancel
          </button>
        ) : null}

        <button
          type="button"
          className="rounded-md bg-teal-700 px-5 py-2 text-sm font-medium text-white hover:bg-teal-800"
          onClick={submit}
        >
          {props.formType !== "create-user" ? "Signup" : "Create"}
        </button>
      </footer>

      {toggle ? (
        <LoadingModal
          toggle={toggle}
          setToggle={setToggle}
          setShow={props.setShow}
          show={props.show}
          formType={props.formType}
        />
      ) : null}

      {actionConfirmation ? (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/30 px-4 backdrop-blur-sm">
          <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-5 shadow-xl">
            <p className="text-sm text-slate-800">
              Are you sure you want to cancel, form details will be lost?
            </p>
            <div className="mt-4 flex justify-end gap-2">
              <button
                type="button"
                className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
                onClick={() => setActionConfirmation(false)}
              >
                No
              </button>
              <button
                type="button"
                className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
                onClick={() => {
                  setActionConfirmation(false);
                  props.close();
                }}
              >
                Yes
              </button>
            </div>
          </div>
        </div>
      ) : null}
    </>
  );
};

export default SignUp;

