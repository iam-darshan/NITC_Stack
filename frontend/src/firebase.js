// Import the functions you need from the SDKs you need
import { initializeApp } from "firebase/app";
import { getAnalytics } from "firebase/analytics";

const firebaseConfig = {
  apiKey: "AIzaSyDrjM9heIWiPsvBRmirsWjpnyzo5Ag80fU",
  authDomain: "nitc-stack.firebaseapp.com",
  projectId: "nitc-stack",
  storageBucket: "nitc-stack.firebasestorage.app",
  messagingSenderId: "1050138295325",
  appId: "1:1050138295325:web:350683ed239cb399041af4",
  measurementId: "G-4ET3L04686"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const analytics = getAnalytics(app);