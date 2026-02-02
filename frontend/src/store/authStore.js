import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { authService } from '../services/supabase'

export const useAuthStore = create(
  persist(
    (set, get) => ({
      user: null,
      session: null,
      profile: null,
      isAuthenticated: false,
      isLoading: true,
      
      // Initialize auth state from Supabase
      initialize: async () => {
        try {
          const session = await authService.getSession()
          
          if (session) {
            const user = session.user
            const profile = await authService.getUserProfile(user.id)
            
            set({
              user,
              session,
              profile,
              isAuthenticated: true,
              isLoading: false
            })
          } else {
            set({
              user: null,
              session: null,
              profile: null,
              isAuthenticated: false,
              isLoading: false
            })
          }
        } catch (error) {
          console.error('Auth initialization error:', error)
          set({
            user: null,
            session: null,
            profile: null,
            isAuthenticated: false,
            isLoading: false
          })
        }
      },
      
      // Sign up
      signUp: async (email, password, metadata) => {
        set({ isLoading: true })
        try {
          const { user, session } = await authService.signUp(email, password, metadata)
          
          if (user && session) {
            const profile = await authService.getUserProfile(user.id)
            set({
              user,
              session,
              profile,
              isAuthenticated: true,
              isLoading: false
            })
          }
          
          return { user, session }
        } catch (error) {
          set({ isLoading: false })
          throw error
        }
      },
      
      // Sign in
      signIn: async (email, password) => {
        set({ isLoading: true })
        try {
          const { user, session } = await authService.signIn(email, password)
          
          if (user && session) {
            const profile = await authService.getUserProfile(user.id)
            set({
              user,
              session,
              profile,
              isAuthenticated: true,
              isLoading: false
            })
          }
          
          return { user, session }
        } catch (error) {
          set({ isLoading: false })
          throw error
        }
      },
      
      // Sign out
      signOut: async () => {
        try {
          await authService.signOut()
        } finally {
          set({
            user: null,
            session: null,
            profile: null,
            isAuthenticated: false,
            isLoading: false
          })
        }
      },
      
      // Update session (called by auth state listener)
      setSession: async (session) => {
        if (session) {
          const profile = await authService.getUserProfile(session.user.id)
          set({
            user: session.user,
            session,
            profile,
            isAuthenticated: true,
            isLoading: false
          })
        } else {
          set({
            user: null,
            session: null,
            profile: null,
            isAuthenticated: false,
            isLoading: false
          })
        }
      },
      
      // Get access token for API calls
      getAccessToken: () => {
        const { session } = get()
        return session?.access_token || null
      },
      
      // Check if user has role
      hasRole: (role) => {
        const { profile } = get()
        if (!profile) return false
        if (Array.isArray(role)) {
          return role.includes(profile.role)
        }
        return profile.role === role
      },
      
      // Check if officer or admin
      isOfficer: () => {
        return get().hasRole(['officer', 'admin'])
      },
      
      // Check if admin
      isAdmin: () => {
        return get().hasRole('admin')
      }
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        profile: state.profile,
        isAuthenticated: state.isAuthenticated
      })
    }
  )
)
