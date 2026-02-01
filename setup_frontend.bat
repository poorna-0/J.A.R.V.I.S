@echo off
cd frontend
call npm install next react react-dom lucide-react tailwindcss postcss autoprefixer typescript @types/node @types/react @types/react-dom
call npx tailwindcss init -p
echo SETUP COMPLETE
