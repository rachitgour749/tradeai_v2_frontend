import React, { Suspense, lazy } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from "./layout/layout";
import "./styles/style.css";
import "./styles/globals.css";
import "./styles/baskets.css";
import "./styles/tabulator.css";
import "./styles/options.css";
import "./styles/loader.css";
import "./styles/membershipScreen.css";
import "./styles/multipleModifyOrder.css";
import "./styles/customTooltip.css";
import "./styles/settings.css";
import "./styles/menuNav.css";
import "./styles/tradeExcel.css";
import "./styles/accordian.css";
import { CompoundContextProvider } from "./context/compoundContext";
import { NotificationProvider } from "./context/NotificationContext";
import { Provider } from "react-redux";
import store from "./redux/store";

// Lazy load pages
const Home = lazy(() => import('./pages/home.jsx'));
const Options = lazy(() => import('./pages/options.jsx'));
const Basket = lazy(() => import('./pages/basket.jsx'));
const Admin = lazy(() => import('./pages/admin.jsx'));
const Equity = lazy(() => import('./pages/equity.jsx'));
const OptionChain = lazy(() => import('./pages/optionChain.jsx'));
const CashEquity = lazy(() => import('./pages/cash&equity.jsx'));
const BasketOptions = lazy(() => import('./pages/BasketOptions.jsx'));
const EditBasketOpton = lazy(() => import('./pages/EditBasketOpton.jsx'));
const FOBasket = lazy(() => import('./pages/FOBasket.jsx'));
const InstanceBasket = lazy(() => import('./pages/InstanceBasket.jsx'));
const Webhook = lazy(() => import('./pages/Webhook.jsx'));
const WebhookClient = lazy(() => import('./pages/WebhookClient.jsx'));
const TradeExcel = lazy(() => import('./pages/trade-excel.jsx'));

const App = () => {
  return (
    <Provider store={store}>
      <NotificationProvider>
        <CompoundContextProvider>
          <Layout>
          <Suspense fallback={<div className="flex h-screen w-screen items-center justify-center">Loading...</div>}>
            <Routes>
              <Route path="/" element={<Navigate to="/home" replace />} />
              <Route path="/home" element={<Home />} />
              <Route path="/options" element={<Options />} />
              <Route path="/basket" element={<Basket />} />
              <Route path="/admin" element={<Admin />} />
              <Route path="/equity" element={<Equity />} />
              <Route path="/optionChain" element={<OptionChain />} />
              <Route path="/cash&equity" element={<CashEquity />} />
              <Route path="/BasketOptions" element={<BasketOptions />} />
              <Route path="/EditBasketOpton" element={<EditBasketOpton />} />
              <Route path="/FOBasket" element={<FOBasket />} />
              <Route path="/InstanceBasket" element={<InstanceBasket />} />
              <Route path="/Webhook" element={<Webhook />} />
              <Route path="/WebhookClient" element={<WebhookClient />} />
              <Route path="/trade-excel" element={<TradeExcel />} />
              {/* Catch-all route */}
              <Route path="*" element={<Navigate to="/home" replace />} />
            </Routes>
          </Suspense>
          </Layout>
        </CompoundContextProvider>
      </NotificationProvider>
    </Provider>
  );
};

export default App;
