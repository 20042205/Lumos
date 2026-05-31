import { motion } from 'motion/react'

interface BlurTextProps {
  text: string
  className?: string
  delay?: number
  stagger?: number
}

export function BlurText({ text, className = '', delay = 0, stagger = 0.08 }: BlurTextProps) {
  const words = text.split(' ')
  return (
    <span className={className} style={{ display: 'inline' }}>
      {words.map((word, i) => (
        <motion.span
          key={i}
          initial={{ opacity: 0, filter: 'blur(10px)' }}
          animate={{ opacity: 1, filter: 'blur(0px)' }}
          transition={{ delay: delay + i * stagger, duration: 0.5, ease: 'easeOut' }}
          style={{ display: 'inline-block', marginRight: '0.25em' }}
        >
          {word}
        </motion.span>
      ))}
    </span>
  )
}
