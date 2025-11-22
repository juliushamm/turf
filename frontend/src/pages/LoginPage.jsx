import React from "react";
import { authService } from "../services/authService";
import { motion } from "framer-motion";

const LoginPage = () => {
  const handleLogin = () => {
    authService.startLogin();
  };

  return (
    <motion.div
      initial={{ opacity: 0, filter: "blur(8px)" }}
      animate={{ opacity: 1, filter: "blur(0px)" }}
      transition={{ duration: 0.8, ease: "easeOut" }}
      className="min-h-screen bg-gray-900 flex items-center justify-center"
    >
      <motion.div
        initial={{ opacity: 0, y: 40 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, ease: "easeOut" }}
        className="bg-gray-800 p-10 rounded-3xl shadow-2xl text-center max-w-sm w-full"
      >
        <motion.h1
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2, duration: 0.6 }}
          className="text-4xl font-bold text-white mb-6"
        >
          Welcome to Turf
        </motion.h1>

        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.35, duration: 0.6 }}
          className="text-gray-400 mb-10"
        >
          Connect with Strava to continue
        </motion.p>

        <motion.button
          whileHover={{ scale: 1.05, y: -2 }}
          whileTap={{ scale: 0.97 }}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.45, duration: 0.6 }}
          onClick={handleLogin}
          className="bg-orange-500 hover:bg-orange-600 px-8 py-3 rounded-xl text-lg font-bold text-white shadow-lg w-full"
        >
          Login with Strava
        </motion.button>
      </motion.div>
    </motion.div>
  );
};

export default LoginPage;
