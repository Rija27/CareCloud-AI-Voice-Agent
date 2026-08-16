import React from "react";

interface HeaderProps {
  title?: string;
}

export const Header: React.FC<HeaderProps> = ({
  title = "CareCloud Patient Registration",
}) => {
  return (
    <header className="bg-blue-700 text-white shadow-md">
      <div className="max-w-7xl mx-auto px-4 py-6">
        <h1 className="text-3xl font-bold">{title}</h1>
        <p className="text-blue-100 mt-2">
          Voice-based AI Patient Registration System
        </p>
      </div>
    </header>
  );
};
