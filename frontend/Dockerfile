FROM mcr.microsoft.com/playwright:v1.61.0-noble
WORKDIR /app
COPY frontend/package*.json ./
RUN npm install
COPY frontend .
EXPOSE 5179
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
