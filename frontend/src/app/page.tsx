'use client'

import { useState, useRef, useEffect } from 'react'
import { Card, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import {
  MapPin, Thermometer, Wind, Sparkles, Layers, Heart,
  Send, Bot, Search, X, ExternalLink, ShoppingBag, Star,
  Palette, Shirt, Footprints, Watch, Handbag, Tie
} from 'lucide-react'

const PAKISTAN_CITIES = ["Karachi", "Lahore", "Islamabad", "Rawalpindi", "Faisalabad", "Multan", "Peshawar", "Quetta", "Sialkot"]

export default function VibeCheckApp() {
  const [city, setCity] = useState('Karachi')
  const [vibe, setVibe] = useState('minimal')
  const [gender, setGender] = useState<string | null>(null)
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [chatHistory, setChatHistory] = useState<any[]>([])
  const [lookbook, setLookbook] = useState<any>(null)
  const chatEndRef = useRef<null | HTMLDivElement>(null)

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [chatHistory])

  const handleSendMessage = async (e?: React.FormEvent) => {
    e?.preventDefault()
    if (!message.trim()) return

    const userMessage = { role: 'user', content: message }
    const updatedHistory = [...chatHistory, userMessage]
    setChatHistory(updatedHistory)
    const currentMessage = message
    setMessage('')
    setLoading(true)

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: currentMessage,
          city,
          vibe,
          gender,
          history: chatHistory.map(m => ({ role: m.role, content: m.content }))
        }),
      })
      const data = await response.json()

      if (data.extracted_context?.city) setCity(data.extracted_context.city)
      if (data.extracted_context?.vibe) setVibe(data.extracted_context.vibe)
      if (data.extracted_context?.gender) setGender(data.extracted_context.gender)

      const botMessage = { role: 'bot', content: data.chat_response }
      setChatHistory(prev => [...prev, botMessage])

      if (data.lookbook && data.lookbook.status !== 'clarifying') {
        setLookbook(data.lookbook)
      }
    } catch (error) {
      console.error('Chat error:', error)
      setChatHistory(prev => [...prev, { role: 'bot', content: "Backend error - make sure it's running!" }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#F5F7F3] text-[#2D3A2E] font-sans selection:bg-[#7FA995]/30">

      {/* Header */}
      <header className="sticky top-0 z-50 bg-[#F5F7F3]/80 backdrop-blur-xl border-b border-[#A8C5A0]/20">
        <div className="max-w-[1600px] mx-auto px-8 py-5 flex items-center justify-between">
          <div className="flex items-center gap-4 group cursor-pointer">
            <div className="bg-gradient-to-br from-[#7FA995] to-[#3D5A4A] p-3 rounded-2xl text-white shadow-xl group-hover:scale-110 transition-transform duration-500">
              <Sparkles size={24} />
            </div>
            <div>
              <h1 className="text-2xl font-black text-[#3D5A4A] tracking-tighter">VibeCheck <span className="text-[#7FA995]">AI</span></h1>
              <div className="flex items-center gap-1.5">
                <div className="w-1.5 h-1.5 rounded-full bg-[#7FA995] animate-pulse" />
                <p className="text-[10px] text-[#6B8F7A] uppercase tracking-[0.2em] font-black">Personal Stylist v3</p>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <div className="hidden md:flex items-center gap-2 px-4 py-2 bg-white/50 rounded-2xl border border-[#A8C5A0]/20">
              <Select value={city} onValueChange={setCity}>
                <SelectTrigger className="w-[140px] border-none bg-transparent h-8 text-xs font-bold focus:ring-0">
                  <MapPin size={14} className="mr-2 text-[#7FA995]" />
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {PAKISTAN_CITIES.map(c => <SelectItem key={c} value={c}>{c}</SelectItem>)}
                </SelectContent>
              </Select>

              <div className="w-px h-4 bg-[#A8C5A0]/30" />

              <Select value={vibe} onValueChange={setVibe}>
                <SelectTrigger className="w-[130px] border-none bg-transparent h-8 text-xs font-bold focus:ring-0">
                  <Palette size={14} className="mr-2 text-[#7FA995]" />
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="minimal">Minimal</SelectItem>
                  <SelectItem value="old money">Old Money</SelectItem>
                  <SelectItem value="boho">Boho</SelectItem>
                  <SelectItem value="traditional">Traditional</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {lookbook && (
              <Button
                variant="outline"
                size="sm"
                onClick={() => setLookbook(null)}
                className="rounded-xl text-xs font-bold border-[#A8C5A0]/30 hover:bg-[#E2725B]/10 hover:text-[#E2725B] hover:border-[#E2725B]/30 transition-all"
              >
                <X size={16} className="mr-1" /> Close Lookbook
              </Button>
            )}
          </div>
        </div>
      </header>

      <div className="max-w-[1600px] mx-auto flex h-[calc(100vh-91px)] overflow-hidden">

        {/* Left Side: Chat (Main Content) */}
        <div className="flex-1 h-full border-r border-[#A8C5A0]/20 bg-white flex flex-col relative">
          <div className="absolute inset-0 bg-[radial-gradient(#A8C5A0_1px,transparent_1px)] [background-size:40px_40px] opacity-[0.03] pointer-events-none" />
          
          {/* Chat Messages */}
          <div className="flex-1 overflow-y-auto p-10 space-y-8 custom-scrollbar relative z-10">
            {!chatHistory.length && !loading && (
              <div className="h-full flex flex-col items-center justify-center text-center space-y-8 max-w-2xl mx-auto">
                <div className="relative">
                  <div className="absolute inset-0 bg-gradient-to-br from-[#7FA995]/30 to-[#5D8B7A]/30 blur-3xl rounded-full scale-150 animate-pulse" />
                  <div className="relative bg-white p-8 rounded-[3rem] shadow-2xl border border-[#A8C5A0]/20 transform hover:rotate-3 transition-transform duration-500">
                    <Bot size={64} className="text-[#7FA995]" />
                  </div>
                </div>
                <div className="space-y-3">
                  <h2 className="text-4xl font-black text-[#3D5A4A] tracking-tighter italic">Your style, reimagined.</h2>
                  <p className="text-sm text-[#6B8F7A] font-medium leading-relaxed max-w-md mx-auto">
                    Tell me about your event, your mood, or just your favorite colors. I'm here to build your perfect Pakistani wardrobe.
                  </p>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full">
                  {[
                    { icon: "👔", text: "Office outfit for Karachi, I'm a guy", color: "bg-blue-50" },
                    { icon: "💒", text: "Wedding guest look for Lahore", color: "bg-rose-50" },
                    { icon: "☕", text: "Casual hangout fit, budget 5000", color: "bg-amber-50" },
                    { icon: "🎓", text: "University style for Islamabad", color: "bg-emerald-50" }
                  ].map((hint, i) => (
                    <Button
                      key={i}
                      variant="outline"
                      className={`text-sm rounded-[1.5rem] justify-start font-bold h-auto py-5 px-6 border-[#A8C5A0]/20 hover:border-[#5D8B7A] hover:bg-white hover:shadow-lg hover:-translate-y-1 transition-all duration-300 group`}
                      onClick={() => setMessage(hint.text)}
                    >
                      <span className={`mr-4 p-2 rounded-xl group-hover:scale-125 transition-transform duration-300`}>{hint.icon}</span>
                      <span className="text-[#3D5A4A]">{hint.text}</span>
                    </Button>
                  ))}
                </div>
              </div>
            )}

            {chatHistory.map((msg, idx) => (
              <div key={idx} className={`flex gap-4 ${msg.role === 'user' ? 'justify-end' : ''} animate-in fade-in slide-in-from-bottom-4 duration-500`}>
                {msg.role === 'bot' && (
                  <div className="w-12 h-12 rounded-2xl bg-[#F5F7F3] flex items-center justify-center text-[#7FA995] shrink-0 border border-[#A8C5A0]/20 shadow-sm">
                    <Bot size={24} />
                  </div>
                )}
                <div className={`max-w-[75%] p-6 rounded-[2rem] shadow-sm ${
                  msg.role === 'user'
                    ? 'bg-gradient-to-br from-[#7FA995] to-[#3D5A4A] text-white rounded-tr-sm shadow-[#7FA995]/20 shadow-xl'
                    : 'bg-white border border-[#A8C5A0]/20 text-[#2D3A2E] rounded-tl-sm'
                }`}>
                  <p className="text-[15px] leading-relaxed font-medium">{msg.content}</p>
                </div>
              </div>
            ))}

            {loading && (
              <div className="flex gap-4 animate-pulse">
                <div className="w-12 h-12 rounded-2xl bg-[#F5F7F3] flex items-center justify-center text-[#7FA995] shrink-0">
                  <Bot size={24} />
                </div>
                <div className="bg-white p-6 rounded-[2rem] border border-[#A8C5A0]/20 flex gap-2 items-center">
                  <div className="w-2 h-2 bg-[#7FA995] rounded-full animate-bounce" />
                  <div className="w-2 h-2 bg-[#5D8B7A] rounded-full animate-bounce [animation-delay:0.2s]" />
                  <div className="w-2 h-2 bg-[#7FA995] rounded-full animate-bounce [animation-delay:0.4s]" />
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>

          {/* Chat Input */}
          <div className="p-8 bg-white border-t border-[#A8C5A0]/10 relative z-10">
            <form onSubmit={handleSendMessage} className="relative max-w-4xl mx-auto w-full group">
              <Input
                placeholder="Describe your perfect look..."
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                disabled={loading}
                className="bg-[#F5F7F3] border-[#A8C5A0]/20 rounded-[2rem] h-16 pl-8 pr-20 text-md font-medium focus-visible:ring-[#7FA995] focus-visible:ring-2 shadow-inner group-hover:shadow-md transition-all duration-300"
              />
              <button
                type="submit"
                disabled={loading || !message.trim()}
                className="absolute right-3 top-1/2 -translate-y-1/2 bg-gradient-to-br from-[#7FA995] to-[#3D5A4A] text-white rounded-2xl h-12 w-12 flex items-center justify-center hover:scale-105 active:scale-95 transition-all disabled:opacity-30 shadow-xl shadow-[#7FA995]/20"
              >
                <Send size={20} />
              </button>
            </form>
            <p className="text-center text-[10px] text-[#6B8F7A] mt-4 font-bold uppercase tracking-widest opacity-40">Press Enter to Send • AI Stylist Powered</p>
          </div>
        </div>

        {/* Right Sidebar: Lookbook (Pinterest thingy) */}
        <div className={`transition-all duration-700 bg-white/40 backdrop-blur-xl border-l border-[#A8C5A0]/20 overflow-y-auto custom-scrollbar ${lookbook ? 'w-[480px] opacity-100' : 'w-0 opacity-0 overflow-hidden border-none'}`}>
          {lookbook && (
            <div className="p-8 space-y-8 pb-20">
              
              {/* Header section in sidebar */}
              <div className="flex items-center justify-between border-b border-[#A8C5A0]/20 pb-4">
                <div className="flex items-center gap-2">
                  <div className="bg-[#7FA995] p-1.5 rounded-lg text-white">
                    <Sparkles size={16} />
                  </div>
                  <h3 className="font-bold text-[#3D5A4A] tracking-tight">Style Lookbook</h3>
                </div>
                <div className="flex items-center gap-1.5 px-3 py-1 bg-white/60 rounded-full border border-[#A8C5A0]/20">
                  <div className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse" />
                  <span className="text-[10px] font-bold text-[#6B8F7A] uppercase tracking-tighter">Live Curation</span>
                </div>
              </div>

              {/* Weather & Fabric Hero */}
              <div className="grid grid-cols-1 gap-5">
                {/* Weather Card - Glassmorphism */}
                <div className="bg-white/80 backdrop-blur-md p-6 rounded-[2rem] border border-white/50 shadow-xl shadow-[#A8C5A0]/10">
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center gap-2">
                      <div className="p-2 bg-[#F5F7F3] rounded-xl text-[#6B8F7A]">
                        <MapPin size={16} />
                      </div>
                      <p className="text-xs font-bold text-[#6B8F7A] uppercase tracking-wider">{lookbook.context?.location}</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <Thermometer size={16} className="text-[#E2725B]" />
                      <p className="text-lg font-bold text-[#3D5A4A]">{lookbook.context?.temperature || 28}°C</p>
                    </div>
                  </div>
                  
                  <div className="flex items-center gap-6">
                    <div className="flex-1 space-y-1">
                      <p className="text-[10px] font-bold text-[#6B8F7A] uppercase tracking-widest opacity-60">Conditions</p>
                      <div className="flex items-center gap-2">
                        <Wind size={14} className="text-[#7FA995]" />
                        <span className="text-sm font-medium text-[#3D5A4A]">{lookbook.context?.humidity || 60}% Humidity</span>
                      </div>
                    </div>
                    <div className="h-10 w-px bg-[#A8C5A0]/20" />
                    <div className="flex-1 space-y-1 text-right">
                      <p className="text-[10px] font-bold text-[#6B8F7A] uppercase tracking-widest opacity-60">Best For</p>
                      <p className="text-sm font-bold text-[#7FA995]">Outdoor Daytime</p>
                    </div>
                  </div>
                </div>

                {/* Fabric Recommendation - Vibrant Hero */}
                <div className="bg-gradient-to-br from-[#7FA995] via-[#5D8B7A] to-[#3D5A4A] p-7 rounded-[2rem] shadow-2xl text-white relative overflow-hidden group">
                  <div className="absolute top-0 right-0 -translate-y-1/4 translate-x-1/4 w-40 h-40 bg-white/10 rounded-full blur-3xl group-hover:bg-white/20 transition-all duration-700" />
                  <div className="relative z-10">
                    <div className="flex items-center gap-2 mb-3">
                      <Layers size={14} className="text-white/70" />
                      <p className="text-[10px] font-bold text-white/70 uppercase tracking-[0.2em]">Stylist Choice</p>
                    </div>
                    <h2 className="text-5xl font-black mb-4 tracking-tighter">{lookbook.recommendations?.fabric || 'Cotton'}</h2>
                    <div className="bg-black/10 backdrop-blur-md p-5 rounded-2xl border border-white/10">
                      <p className="text-xs font-light leading-relaxed text-white/90 italic">
                        "{lookbook.recommendations?.reasoning || 'Perfect for the weather and occasion.'}"
                      </p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Complete Your Look */}
              {lookbook.styling_board?.length > 0 && (
                <div className="space-y-5">
                  <div className="flex items-center gap-2 px-2">
                    <div className="w-8 h-[1px] bg-[#A8C5A0]/40" />
                    <h3 className="text-[10px] font-black text-[#6B8F7A] uppercase tracking-[0.3em]">Style Strategy</h3>
                    <div className="flex-1 h-[1px] bg-[#A8C5A0]/40" />
                  </div>

                  <div className="space-y-6">
                    {lookbook.styling_board.map((style: any, idx: number) => (
                      <div key={idx} className="bg-white/80 backdrop-blur-sm p-6 rounded-[2rem] border border-white shadow-xl shadow-[#A8C5A0]/5 space-y-6 group">
                        {/* Outfit Base */}
                        <div className="flex items-start gap-4">
                          <div className="p-4 bg-[#F5F7F3] rounded-2xl text-[#7FA995] group-hover:scale-110 transition-transform duration-500">
                            <Shirt size={28} />
                          </div>
                          <div className="space-y-1">
                            <p className="text-[10px] font-black text-[#6B8F7A] uppercase tracking-widest">The Core Piece</p>
                            <p className="text-lg font-bold text-[#2D3A2E] tracking-tight leading-tight">{style.outfit_base}</p>
                          </div>
                        </div>

                        {/* Accessories Grid */}
                        <div className="grid grid-cols-2 gap-3">
                          <div className="p-4 bg-white rounded-2xl border border-[#A8C5A0]/10 flex flex-col items-center text-center gap-2">
                            <Footprints size={20} className="text-[#7FA995]" />
                            <div className="space-y-0.5">
                              <p className="text-[9px] font-black text-[#6B8F7A] uppercase tracking-tighter opacity-60">Footwear</p>
                              <p className="text-[11px] font-bold text-[#2D3A2E] line-clamp-1">{style.accessory}</p>
                            </div>
                          </div>
                          <div className="p-4 bg-white rounded-2xl border border-[#A8C5A0]/10 flex flex-col items-center text-center gap-2">
                            <Watch size={20} className="text-[#7FA995]" />
                            <div className="space-y-0.5">
                              <p className="text-[9px] font-black text-[#6B8F7A] uppercase tracking-tighter opacity-60">Accents</p>
                              <p className="text-[11px] font-bold text-[#2D3A2E] line-clamp-1">{style.jewelry}</p>
                            </div>
                          </div>
                        </div>

                        {/* Color Palette - Premium Swatches */}
                        {style.color_palette && (
                          <div className="pt-4 border-t border-[#A8C5A0]/10">
                            <div className="flex items-center justify-between mb-3">
                              <p className="text-[9px] font-black text-[#6B8F7A] uppercase tracking-widest">Color Story</p>
                              <div className="flex gap-1">
                                {style.style_keywords?.slice(0, 2).map((k: string, i: number) => (
                                  <span key={i} className="text-[8px] font-bold text-[#7FA995] bg-[#7FA995]/10 px-2 py-0.5 rounded-full uppercase tracking-tighter">{k}</span>
                                ))}
                              </div>
                            </div>
                            <div className="flex gap-3">
                              {style.color_palette.slice(0, 3).map((color: string, i: number) => (
                                <div key={i} className="flex-1 h-12 rounded-xl border-4 border-white shadow-lg relative group/color cursor-pointer" style={{ backgroundColor: color }}>
                                  <div className="absolute inset-0 bg-black opacity-0 group-hover/color:opacity-20 transition-opacity rounded-lg" />
                                  <span className="absolute -bottom-6 left-1/2 -translate-x-1/2 text-[8px] font-bold text-[#6B8F7A] opacity-0 group-hover/color:opacity-100 transition-opacity uppercase tracking-tighter whitespace-nowrap">{color}</span>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Shop Discovery - Pinterest Masonry Style */}
              {lookbook.recommendations?.items && (
                <div className="space-y-5 pb-10">
                  <div className="flex items-center gap-2 px-2">
                    <div className="w-8 h-[1px] bg-[#A8C5A0]/40" />
                    <h3 className="text-[10px] font-black text-[#6B8F7A] uppercase tracking-[0.3em]">Shop the Vibe</h3>
                    <div className="flex-1 h-[1px] bg-[#A8C5A0]/40" />
                  </div>

                  <div className="grid grid-cols-1 gap-6">
                    {lookbook.recommendations.items.map((item: any, idx: number) => (
                      <div
                        key={idx}
                        className="group bg-white rounded-[2rem] border border-[#A8C5A0]/10 shadow-xl shadow-[#A8C5A0]/5 hover:shadow-2xl hover:shadow-[#7FA995]/10 transition-all duration-500 overflow-hidden flex flex-col relative"
                      >
                        {/* Price Badge */}
                        <div className="absolute top-4 left-4 z-20">
                          <div className="bg-white/90 backdrop-blur-md px-3 py-1 rounded-full shadow-sm border border-[#A8C5A0]/20">
                            <span className="text-[10px] font-black text-[#5D8B7A] tracking-tighter">
                              {idx % 3 === 0 ? '$$$' : idx % 3 === 1 ? '$$' : '$'} <span className="text-[#6B8F7A]/40 ml-0.5">PKR</span>
                            </span>
                          </div>
                        </div>

                        {/* Image Container */}
                        <div className="h-64 bg-[#F5F7F3] relative overflow-hidden">
                          {item.image ? (
                            <img
                              src={item.image}
                              alt={item.name}
                              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-[1.5s] ease-out"
                            />
                          ) : (
                            <div className="w-full h-full flex items-center justify-center bg-gradient-to-br from-[#F5F7F3] to-[#E8EDE6]">
                              <span className="text-6xl font-black text-[#7FA995]/10 uppercase tracking-tighter select-none">
                                {item.brand?.slice(0, 2) || 'VB'}
                              </span>
                            </div>
                          )}

                          {/* Hover Overlay */}
                          <div className="absolute inset-0 bg-black/20 opacity-0 group-hover:opacity-100 transition-opacity duration-500 flex items-center justify-center backdrop-blur-[2px]">
                            <div className="flex flex-col gap-2 scale-90 group-hover:scale-100 transition-transform duration-500">
                              <a 
                                href={item.link} 
                                target="_blank" 
                                rel="noopener noreferrer"
                                className="bg-white text-[#3D5A4A] px-6 py-2.5 rounded-full font-bold text-xs shadow-xl hover:bg-[#7FA995] hover:text-white transition-all flex items-center gap-2"
                              >
                                <ShoppingBag size={14} />
                                View Store
                              </a>
                              <button 
                                onClick={() => {
                                  navigator.clipboard.writeText(item.link);
                                  alert("Link copied to clipboard!");
                                }}
                                className="bg-white/20 backdrop-blur-md text-white border border-white/30 px-6 py-2.5 rounded-full font-bold text-xs shadow-xl hover:bg-white/40 transition-all flex items-center gap-2"
                              >
                                <ExternalLink size={14} />
                                Copy Link
                              </button>
                            </div>
                          </div>
                        </div>

                        {/* Store Info */}
                        <div className="p-6 space-y-2">
                          <div className="flex items-center justify-between">
                            <p className="text-[10px] font-black text-[#7FA995] uppercase tracking-[0.2em]">{item.brand}</p>
                            <div className="flex gap-0.5">
                              {[1,2,3,4,5].map(s => <Star key={s} size={8} className="fill-[#7FA995] text-[#7FA995]" />)}
                            </div>
                          </div>
                          <h5 className="text-sm font-bold text-[#2D3A2E] leading-snug line-clamp-2 group-hover:text-[#5D8B7A] transition-colors">
                            {item.name}
                          </h5>
                          <p className="text-[11px] text-[#6B8F7A] line-clamp-2 leading-relaxed opacity-80 font-medium">
                            {item.content || `Exclusive ${item.brand} collection curated for your style.`}
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
