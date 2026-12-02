import React from 'react';
import { Outlet } from 'react-router-dom';
import BrandMark from '../../components/Brand/BrandMark';

export default function AuthLayout() {
  return <div className="min-h-screen bg-ui-bg text-ui-text-primary">
    <header className="mx-auto flex h-20 max-w-[1320px] items-center px-5 sm:px-10"><BrandMark size={34}/><span className="ml-3 text-lg font-semibold tracking-tight">CodeSmiths</span></header>
    <main id="main-content" className="mx-auto grid max-w-[1320px] gap-12 px-5 py-10 sm:px-10 lg:min-h-[calc(100vh-5rem)] lg:grid-cols-[1.15fr_.85fr] lg:items-center lg:py-16"><Outlet /></main>
  </div>;
}
