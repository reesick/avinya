import { Outlet } from 'react-router-dom'
import Navbar from './Navbar'
import Sidebar from './Sidebar'
import ChatWidget from '../chatbot/ChatWidget'
import ChatWindow from '../chatbot/ChatWindow'
import { useUIStore } from '../../store/uiStore'

const AppLayout = () => {
  const { isChatOpen } = useUIStore()

  return (
    <div className="flex h-screen overflow-hidden bg-white-50">
      <Sidebar />

      <div className="flex-1 flex flex-col relative">
        <Navbar />
        <main className="flex-1 overflow-y-auto px-6 py-6 scrollbar-thin scrollbar-thumb-gray-300 scrollbar-track-transparent bg-white-50">
          <div className="max-w-7xl mx-auto pb-20">
            <Outlet />
          </div>
        </main>
      </div>

      <ChatWidget />
      {isChatOpen && <ChatWindow />}
    </div>
  )
}

export default AppLayout
