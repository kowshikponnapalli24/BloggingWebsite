import { baseURL } from './baseURL.js';
const API_BASE_URL = `${baseURL}/api`;
const headers = (extra={}) => ({...(localStorage.getItem('accessToken') ? {Authorization:`Bearer ${localStorage.getItem('accessToken')}`} : {}), ...extra});
async function request(path, options={}, retried=false) { let response=await fetch(`${API_BASE_URL}${path}`,{...options,headers:headers(options.headers||{})}); if(response.status===401 && !retried && localStorage.getItem('refreshToken')) { const refresh=await fetch(`${API_BASE_URL}/auth/refresh/`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({refresh:localStorage.getItem('refreshToken')})}); if(refresh.ok){const t=await refresh.json();if(t.access)localStorage.setItem('accessToken',t.access);if(t.refresh)localStorage.setItem('refreshToken',t.refresh);return request(path,options,true);} localStorage.removeItem('accessToken');localStorage.removeItem('refreshToken');localStorage.removeItem('user'); } const data=await response.json().catch(()=>({})); if(!response.ok) throw new Error(data.message || data.detail || 'Request failed'); return data; }
export const api = {
 login:(email,password)=>request('/auth/login/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email,password})}),
 logout:()=>request('/auth/logout/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({refresh:localStorage.getItem('refreshToken')})}),
 register:(name,email,password)=>request('/auth/register/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name,email,password})}),
 getAllPosts:(params={})=>request(`/posts/?${new URLSearchParams(params)}`),
 getMyPosts:()=>request('/posts/my-posts/'), getPostById:id=>request(`/posts/${id}/`),
 createPost:data=>request('/posts/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}),
 updatePost:(id,data)=>request(`/posts/${id}/`,{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}),
 deletePost:id=>request(`/posts/${id}/`,{method:'DELETE'}),
 likePost:id=>request(`/posts/${id}/like/`,{method:'POST'}), unlikePost:id=>request(`/posts/${id}/like/`,{method:'DELETE'}),
 getComments:id=>request(`/posts/${id}/comments/`), addComment:(id,content)=>request(`/posts/${id}/comments/`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({content})}), deleteComment:id=>request(`/comments/${id}/`,{method:'DELETE'}),
 getProfile:()=>request('/profile/'), updateProfile:data=>request('/profile/',{method:'PATCH',body:data}),
 follow:id=>request(`/users/${id}/follow/`,{method:'POST'}), unfollow:id=>request(`/users/${id}/follow/`,{method:'DELETE'}),
 getNotifications:()=>request('/notifications/'), markNotificationsRead:()=>request('/notifications/',{method:'POST'}),
 requestPasswordReset:email=>request('/auth/password-reset/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email})}), resetPassword:(token,password)=>request('/auth/password-reset/confirm/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token,password})}),
 adminDashboard:()=>request('/admin/dashboard/'), createAdminUser:data=>request('/admin/users/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
};
