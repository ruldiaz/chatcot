import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Send, Upload, Package, MessageCircle, X } from 'lucide-react';

const API_BASE_URL = 'http://localhost:8000';

function App() {
  const [messages, setMessages] = useState<{ text: string, sender: 'user' | 'bot' }[]>([]);
  const [input, setInput] = useState('');
  const [tenantId, setTenantId] = useState('tenant_test_001');
  const [file, setFile] = useState<File | null>(null);
  const [uploadStatus, setUploadStatus] = useState('');
  const chatEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(scrollToBottom, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;
    
    const userMsg = { text: input, sender: 'user' as const };
    setMessages(prev => [...prev, userMsg]);
    setInput('');

    try {
      const response = await axios.post(`${API_BASE_URL}/chat`, {
        message: input
      }, {
        headers: { 'X-Tenant-ID': tenantId }
      });
      
      const botResponse = response.data.response;
      const responseText = typeof botResponse === 'string' 
        ? botResponse 
        : (botResponse.text || JSON.stringify(botResponse));
      
      setMessages(prev => [...prev, { text: responseText, sender: 'bot' }]);
    } catch (error) {
      setMessages(prev => [...prev, { text: 'Error al conectar con el servidor.', sender: 'bot' }]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setUploadStatus('Subiendo...');

    const formData = new FormData();
    formData.append('file', file);

    try {
      await axios.post(`${API_BASE_URL}/upload-inventory`, formData, {
        headers: { 
          'X-Tenant-ID': tenantId,
          'Content-Type': 'multipart/form-data'
        }
      });
      setUploadStatus('¡Inventario cargado con éxito!');
      setFile(null);
    } catch (error: any) {
      const errorMsg = error.response?.data?.detail || 'Error al subir el archivo.';
      setUploadStatus(`Error: ${errorMsg}`);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 flex flex-col md:flex-row">
      {/* Sidebar - Panel de Control */}
      <div className="w-full md:w-64 bg-slate-800 text-white p-6 space-y-8">
        <div className="flex items-center space-x-2">
          <Package className="w-8 h-8 text-blue-400" />
          <h1 className="text-xl font-bold">Quoting AI</h1>
        </div>

        <div className="space-y-4">
          <label className="block text-sm font-medium text-gray-400">ID de Cliente (Tenant)</label>
          <input 
            type="text" 
            value={tenantId}
            onChange={(e) => setTenantId(e.target.value)}
            className="w-full bg-slate-700 border border-slate-600 rounded p-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div className="space-y-4 pt-4 border-t border-slate-700">
          <label className="block text-sm font-medium text-gray-400 text-center">Cargar Inventario (.md / .csv)</label>
          <div className="flex flex-col items-center justify-center border-2 border-dashed border-slate-600 rounded-lg p-4 hover:border-blue-400 transition-colors">
            <input 
              type="file" 
              className="hidden" 
              id="fileInput"
              accept=".md,.csv"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
            />
            <label htmlFor="fileInput" className="cursor-pointer text-center">
              <Upload className="w-8 h-8 mx-auto text-slate-400" />
              <span className="mt-2 text-xs block text-slate-300">
                {file ? file.name : "Seleccionar archivo"}
              </span>
            </label>
          </div>
          {file && (
            <button 
              onClick={handleUpload}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded transition-colors text-sm"
            >
              Procesar Inventario
            </button>
          )}
          {uploadStatus && (
            <p className="text-xs text-center text-blue-300 mt-2 italic">{uploadStatus}</p>
          )}
        </div>
      </div>

      {/* Main Content - Chat Area */}
      <div className="flex-1 flex flex-col h-screen max-h-screen">
        <header className="bg-white shadow-sm p-4 flex justify-between items-center">
          <h2 className="text-lg font-semibold text-gray-700">Chat de Cotización</h2>
          <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">Activo</span>
        </header>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center text-gray-400 mt-20">
              <MessageCircle className="w-16 h-16 mx-auto opacity-20" />
              <p className="mt-4">Inicia una conversación para cotizar productos</p>
            </div>
          )}
          {messages.map((m, i) => (
            <div key={i} className={`flex ${m.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-[80%] rounded-lg p-3 ${
                m.sender === 'user' 
                ? 'bg-blue-600 text-white rounded-br-none' 
                : 'bg-white text-gray-800 shadow-sm rounded-bl-none border border-gray-100'
              }`}>
                <p className="text-sm whitespace-pre-wrap">{m.text}</p>
              </div>
            </div>
          ))}
          <div ref={chatEndRef} />
        </div>

        {/* Input */}
        <div className="p-4 bg-white border-t">
          <div className="flex space-x-2 max-w-4xl mx-auto">
            <input 
              type="text" 
              placeholder="Pregunta por un producto (ej: abrazadera, aceite...)"
              className="flex-1 border rounded-full px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSend()}
            />
            <button 
              onClick={handleSend}
              className="bg-blue-600 text-white p-2 rounded-full hover:bg-blue-700 transition-colors"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
