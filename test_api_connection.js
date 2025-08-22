// Simple test to verify API connection
console.log('Testing API connection...');

fetch('http://localhost:8000/api/analysis/dashboard')
  .then(response => {
    console.log('Response status:', response.status);
    console.log('Response headers:', Object.fromEntries(response.headers));
    return response.json();
  })
  .then(data => {
    console.log('API Response:', data);
    console.log('✅ API connection successful!');
  })
  .catch(error => {
    console.error('❌ API connection failed:', error);
  });
