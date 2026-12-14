import React,{createContext,useState,useContext,useEffect} from 'react';
const AuthContext=createContext(); export const useAuth=()=>{const c=useContext(AuthContext);if(!c)throw new Error('useAuth must be used within AuthProvider');return c;};
export const AuthProvider=({children})=>{const [user,setUser]=useState(null);const [loading,setLoading]=useState(true);useEffect(()=>{try{const u=localStorage.getItem('user');if(u&&localStorage.getItem('accessToken'))setUser(JSON.parse(u));else{localStorage.removeItem('user');localStorage.removeItem('accessToken');localStorage.removeItem('refreshToken');}}catch{localStorage.clear();}setLoading(false);},[]);
const login=(u,tokens)=>{setUser(u);localStorage.setItem('user',JSON.stringify(u));if(tokens?.access)localStorage.setItem('accessToken',tokens.access);if(tokens?.refresh)localStorage.setItem('refreshToken',tokens.refresh);};
const logout=()=>{setUser(null);['user','accessToken','refreshToken'].forEach(k=>localStorage.removeItem(k));};
return <AuthContext.Provider value={{user,login,logout,loading,setUser}}>{children}</AuthContext.Provider>;};
