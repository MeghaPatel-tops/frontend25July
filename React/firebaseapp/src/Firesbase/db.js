import { initializeApp } from "firebase/app";
import { getAuth } from "firebase/auth";
import { getFirestore } from "firebase/firestore";
import { getStorage } from "firebase/storage";

const firebaseConfig = {
  apiKey: "AIzaSyBensSZ06VqN14HPiKYRYmZVyu8fIv01R4",
  authDomain: "july25db.firebaseapp.com",
  projectId: "july25db",
  storageBucket: "july25db.firebasestorage.app",
  messagingSenderId: "612571834537",
  appId: "1:612571834537:web:501fda425d311a2d10a1b8",
  measurementId: "G-M6YW0G08QR"
};;

// Initialize Firebase
const app = initializeApp(firebaseConfig);

// Initialize services
export const auth = getAuth(app);
export const db = getFirestore(app);
export const storage = getStorage(app);