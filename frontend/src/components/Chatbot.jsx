import React, { useState } from 'react';
import { chatbot } from '../services/api';
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { MessageSquare, X } from "lucide-react"
import { ScrollArea } from "@/components/ui/scroll-area"

const Chatbot = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    { role: 'bot', content: 'Hello! I am your Municipal Assistant. How can I help?' }
  ]);
  const [options] = useState([
    "Which department will handle my complaint?",
    "What is my complaint status?",
    "How long will it take?",
    "How do I upload an issue?"
  ]);

  const handleOptionClick = async (opt) => {
    // Add user message
    const newMsgs = [...messages, { role: 'user', content: opt }];
    setMessages(newMsgs);

    try {
        const res = await chatbot.query({ message: opt });
        setMessages([...newMsgs, { role: 'bot', content: res.data.response }]);
    } catch (e) {
        setMessages([...newMsgs, { role: 'bot', content: "Sorry, I encountered an error." }]);
    }
  };

  return (
    <div className="fixed bottom-6 right-6 z-[999]">
      {!isOpen && (
        <Button 
            onClick={() => setIsOpen(true)} 
            className="rounded-full h-14 w-14 shadow-lg bg-blue-600 hover:bg-blue-700"
        >
            <MessageSquare className="h-6 w-6 text-white" />
        </Button>
      )}

      {isOpen && (
        <Card className="w-[350px] h-[500px] flex flex-col shadow-2xl">
            <CardHeader className="bg-blue-600 text-white p-4 rounded-t-lg flex flex-row justify-between items-center">
                <CardTitle className="text-md">Municipal Support</CardTitle>
                <Button variant="ghost" size="icon" className="text-white hover:bg-blue-700 h-8 w-8" onClick={() => setIsOpen(false)}>
                    <X className="h-4 w-4" />
                </Button>
            </CardHeader>
            <CardContent className="flex-1 p-0 flex flex-col">
                <ScrollArea className="flex-1 p-4 space-y-4">
                    {messages.map((m, i) => (
                        <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'} mb-4`}>
                            <div className={`max-w-[80%] p-3 rounded-lg text-sm ${
                                m.role === 'user' 
                                ? 'bg-blue-600 text-white rounded-br-none' 
                                : 'bg-slate-100 text-slate-800 rounded-bl-none'
                            }`}>
                                {m.content}
                            </div>
                        </div>
                    ))}
                </ScrollArea>
                
                <div className="p-4 border-t border-slate-200 bg-slate-50 grid grid-cols-1 gap-2">
                    {options.map((opt, i) => (
                        <Button 
                            key={i} 
                            variant="outline" 
                            className="text-xs justify-start h-auto py-2 text-left whitespace-normal"
                            onClick={() => handleOptionClick(opt)}
                        >
                            {opt}
                        </Button>
                    ))}
                </div>
            </CardContent>
        </Card>
      )}
    </div>
  );
};

export default Chatbot;
