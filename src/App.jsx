import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { LanguageProvider } from "./context/LanguageContext";
import ProtectedRoute from "./components/ProtectedRoute";
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import ForgotPasswordPage from "./pages/ForgotPasswordPage";
import DashboardPage from "./pages/DashboardPage";
import CropRecommendationPage from "./pages/CropRecommendationPage";
import YieldPredictionPage from "./pages/YieldPredictionPage";
import DiseaseDetectionPage from "./pages/DiseaseDetectionPage";
import FertilizerPage from "./pages/FertilizerPage";
import WeatherPage from "./pages/WeatherPage";
import IrrigationPage from "./pages/IrrigationPage";
import AssistantPage from "./pages/AssistantPage";
import AdminPage from "./pages/AdminPage";
import DatabasePage from "./pages/DatabasePage";
import IoTMonitorPage from "./pages/IoTMonitorPage";
import PestRiskPage from "./pages/PestRiskPage";
import MarketProfitPage from "./pages/MarketProfitPage";
import SatelliteMapPage from "./pages/SatelliteMapPage";
import SchemesPage from "./pages/SchemesPage";
import ExpertPage from "./pages/ExpertPage";
import ProfilePage from "./pages/ProfilePage";
import ReportsPage from "./pages/ReportsPage";

export default function App() {
  return (
    <LanguageProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />

            <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
            <Route path="/crop-recommendation" element={<ProtectedRoute><CropRecommendationPage /></ProtectedRoute>} />
            <Route path="/yield-prediction" element={<ProtectedRoute><YieldPredictionPage /></ProtectedRoute>} />
            <Route path="/disease-detection" element={<ProtectedRoute><DiseaseDetectionPage /></ProtectedRoute>} />
            <Route path="/fertilizer" element={<ProtectedRoute><FertilizerPage /></ProtectedRoute>} />
            <Route path="/weather" element={<ProtectedRoute><WeatherPage /></ProtectedRoute>} />
            <Route path="/irrigation" element={<ProtectedRoute><IrrigationPage /></ProtectedRoute>} />
            <Route path="/assistant" element={<ProtectedRoute><AssistantPage /></ProtectedRoute>} />
            <Route path="/iot" element={<ProtectedRoute><IoTMonitorPage /></ProtectedRoute>} />
            <Route path="/pest-risk" element={<ProtectedRoute><PestRiskPage /></ProtectedRoute>} />
            <Route path="/market-profit" element={<ProtectedRoute><MarketProfitPage /></ProtectedRoute>} />
            <Route path="/satellite-map" element={<ProtectedRoute><SatelliteMapPage /></ProtectedRoute>} />
            <Route path="/schemes" element={<ProtectedRoute><SchemesPage /></ProtectedRoute>} />
            <Route path="/reports" element={<ProtectedRoute><ReportsPage /></ProtectedRoute>} />
            <Route path="/profile" element={<ProtectedRoute><ProfilePage /></ProtectedRoute>} />

            <Route path="/expert" element={<ProtectedRoute allowedRoles={["expert", "admin"]}><ExpertPage /></ProtectedRoute>} />
            <Route path="/admin" element={<ProtectedRoute adminOnly><AdminPage /></ProtectedRoute>} />
            <Route path="/database" element={<ProtectedRoute adminOnly><DatabasePage /></ProtectedRoute>} />

            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </LanguageProvider>
  );
}
