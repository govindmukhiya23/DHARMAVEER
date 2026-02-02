import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/authStore'

// Layouts
import PublicLayout from './layouts/PublicLayout'
import DashboardLayout from './layouts/DashboardLayout'

// Public Pages
import HomePage from './pages/HomePage'
import FakePostsPage from './pages/FakePostsPage'
import RealPostsPage from './pages/RealPostsPage'
import PostDetailsPage from './pages/PostDetailsPage'
import LoginPage from './pages/LoginPage'

// Officer Pages
import OfficerDashboard from './pages/officer/OfficerDashboard'
import AlertsPage from './pages/officer/AlertsPage'
import AnalyzePage from './pages/officer/AnalyzePage'
import CampaignsPage from './pages/officer/CampaignsPage'
import CampaignDetailsPage from './pages/officer/CampaignDetailsPage'

// Protected Route Component
const ProtectedRoute = ({ children, allowedRoles }) => {
  const { user, isAuthenticated } = useAuthStore()
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  
  if (allowedRoles && !allowedRoles.includes(user?.role)) {
    return <Navigate to="/" replace />
  }
  
  return children
}

function App() {
  return (
    <Routes>
      {/* Public Routes */}
      <Route element={<PublicLayout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/fake" element={<FakePostsPage />} />
        <Route path="/real" element={<RealPostsPage />} />
        <Route path="/post/:postId" element={<PostDetailsPage />} />
        <Route path="/login" element={<LoginPage />} />
      </Route>
      
      {/* Officer/Admin Routes */}
      <Route
        element={
          <ProtectedRoute allowedRoles={['officer', 'admin']}>
            <DashboardLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/dashboard" element={<OfficerDashboard />} />
        <Route path="/alerts" element={<AlertsPage />} />
        <Route path="/analyze" element={<AnalyzePage />} />
        <Route path="/campaigns" element={<CampaignsPage />} />
        <Route path="/campaigns/:campaignId" element={<CampaignDetailsPage />} />
      </Route>
      
      {/* 404 */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default App
