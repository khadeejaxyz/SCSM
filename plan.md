# Smart Municipal Complaint Management System (SMCMS) Implementation Plan

## Phase 1: Setup & Infrastructure
- [ ] Install backend dependencies (fastapi, uvicorn, python-multipart, google-genai, pyjwt, passlib, motor)
- [ ] Install frontend dependencies (axios, react-hook-form, zod, lucide-react, sonner)
- [ ] Configure environment variables (Gemini Key, Mongo URL, JWT Secret)

## Phase 2: Backend Core
- [ ] **Auth Module**:
    - [ ] Models: User (Citizen), Admin, Department
    - [ ] Routes: /auth/citizen/login, /auth/admin/login, /auth/dept/login
- [ ] **Gemini Service**:
    - [ ] Implement `GeminiService` for text/image analysis
    - [ ] Complaint Classification logic
- [ ] **Complaint Module**:
    - [ ] Models: Complaint (with status, dept, priority, timeline)
    - [ ] Routes: POST /complaints (submit), GET /complaints (list), PATCH /complaints/{id} (update)
- [ ] **Chatbot Module**:
    - [ ] Simple rule-based/button-based chatbot endpoint

## Phase 3: Frontend Development
- [ ] **Auth UI**: Login/Register pages with role selection
- [ ] **Citizen Portal**:
    - [ ] Dashboard with "File Complaint" button
    - [ ] Complaint Form (Text + Image upload)
    - [ ] My Complaints list with status
    - [ ] Floating Chatbot Widget
- [ ] **Admin Portal**:
    - [ ] Dashboard showing all complaints
    - [ ] Department override functionality
- [ ] **Department Portal**:
    - [ ] Task board for specific department
    - [ ] Status update (In Progress -> Fixed)

## Phase 4: Integration & Testing
- [ ] Connect Frontend to Backend
- [ ] Test Gemini Integration with real images
- [ ] Verify Role-based access
- [ ] End-to-End Testing using Testing Agent
