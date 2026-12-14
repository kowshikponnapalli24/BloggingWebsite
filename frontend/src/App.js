
import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import HomePage from './pages/HomePage';
import MyPostsPage from './pages/MyPostsPage';
import CreatePostPage from './pages/CreatePostPage';
import EditPostPage from './pages/EditPostPage';
import PostDetailPage from './pages/PostDetailPage';
import ProfilePage from './pages/ProfilePage';
import NotificationsPage from './pages/NotificationsPage';
import AdminDashboardPage from './pages/AdminDashboardPage';
import PasswordResetPage from './pages/PasswordResetPage';
import { useAuth } from './context/AuthContext';

function App() {
  const { user } = useAuth();

  return (
    <div className="App min-h-screen bg-black">
      <Toaster position="top-center" />
      <Routes>
        <Route path="/password-reset" element={<PasswordResetPage />} />
        <Route path="/login" element={user ? <Navigate to="/" /> : <LoginPage />} />
        <Route path="/signup" element={user ? <Navigate to="/" /> : <SignupPage />} />
        <Route path="/" element={user ? <HomePage /> : <Navigate to="/login" />} />
        <Route path="/my-posts" element={user ? <MyPostsPage /> : <Navigate to="/login" />} />
        <Route path="/create" element={user ? <CreatePostPage /> : <Navigate to="/login" />} />
        <Route path="/edit/:id" element={user ? <EditPostPage /> : <Navigate to="/login" />} />
        <Route path="/post/:id" element={user ? <PostDetailPage /> : <Navigate to="/login" />} />
        <Route path="/profile" element={user ? <ProfilePage /> : <Navigate to="/login" />} />
        <Route path="/notifications" element={user ? <NotificationsPage /> : <Navigate to="/login" />} />
        <Route path="/admin-dashboard" element={user?.is_staff ? <AdminDashboardPage /> : <Navigate to="/" />} />
      </Routes>
    </div>
  );
}

export default App;
