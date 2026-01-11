import React from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import MobileNav from './MobileNav';
import Header from './Header';

const Layout = () => {
  return (
    <div className="app-container">
      <Sidebar />
      <div className="main-content">
        <Header />
        <div className="p-4 md:p-6">
          <Outlet />
        </div>
      </div>
      <MobileNav />
    </div>
  );
};

export default Layout;
