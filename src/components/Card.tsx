import { ReactNode } from 'react'

interface CardProps {
  children: ReactNode
  className?: string
  onClick?: () => void
  hover?: boolean
}

const Card = ({ children, className = '', onClick, hover = false }: CardProps) => {
  return (
    <div
      onClick={onClick}
      className={`
        ${hover ? 'card-hover' : 'card-premium'}
        ${onClick ? 'cursor-pointer' : ''}
        ${className}
      `}
    >
      {/* Subtle shine effect */}
      <div className="absolute inset-0 bg-gradient-to-tr from-white/5 to-transparent opacity-0 hover:opacity-100 transition-opacity duration-500 pointer-events-none" />
      
      {children}
    </div>
  )
}

export { Card }
export default Card
