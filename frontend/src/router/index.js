import { createRouter, createWebHistory } from 'vue-router';


const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import(/* webpackChunkName: "home" */ '@/views/HomeView.vue'),
  },
  {
    path: '/about',
    name: 'About',
    component: () => import(/* webpackChunkName: "about" */ '@/views/AboutView.vue'),
  },
  {
    path: '/contact',
    name: 'Contact',
    component: () => import(/* webpackChunkName: "about" */ '@/views/ContactView.vue'),
  },
  {
    path: '/wait',
    name: 'Wait for activation',
    component: () => import(/* webpackChunkName: "about" */ '@/views/WaitView.vue'),
  },
  {
    path: '/reset',
    name: 'Reset your password',
    component: () => import(/* webpackChunkName: "about" */ '@/views/ResetPasswordView.vue'),
  },
  {
    path: '/forgot',
    name: 'Forgot your password',
    component: () => import(/* webpackChunkName: "about" */ '@/views/ForgotPasswordView.vue'),
  },
  {
    path: '/activate',
    name: 'Activate your account',
    component: () => import(/* webpackChunkName: "about" */ '@/views/ActivateView.vue'),
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import(/* webpackChunkName: "login" */ '@/views/LoginView.vue'),
  },
  {
    path: '/change-password',
    name: 'Change password',
    component: () => import(/* webpackChunkName: "login" */ '@/views/ChangePasswordView.vue'),
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import(/* webpackChunkName: "profile" */ '@/views/YourProfileView.vue'),
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import(/* webpackChunkName: "register" */ '@/views/RegisterView.vue'),
  },
  {
    path: '/rules',
    name: 'Rules of our service',
    component: () => import(/* webpackChunkName: "login" */ '@/views/RulesView.vue'),
  },
  {
    path: '/unauthorized',
    name: 'Unauthorized',
    component: () => import(/* webpackChunkName: "login" */ '@/views/NotAuthorizedView.vue')
  },
  {
    path: '/searches',
    name: 'Your searches',
    component: () => import(/* webpackChunkName: "login" */ '@/views/YourSearchesView.vue')
  },
  {
    path: '/search',
    name: 'Search',
    component: () => import(/* webpackChunkName: "login" */ '@/views/SearchView.vue')
  },
  {
    path: '/admin',
    name: 'Admin Dashboard',
    component: () => import(/* webpackChunkName: "login" */ '@/views/AdminView.vue')
  },
  {
    path: '/:catchAll(.*)',
    name: 'Not Found',
    component: () => import(/* webpackChunkName: "login" */ '@/views/NotFoundView.vue')
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
