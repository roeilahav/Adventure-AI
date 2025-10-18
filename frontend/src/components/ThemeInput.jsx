import { useState, useEffect, useRef } from "react"
import { motion, AnimatePresence } from "framer-motion"
import "./ThemeInput.css"

function ThemeInput({ onSubmit }) {
    const [theme, setTheme] = useState("");
    const [error, setError] = useState("")
    const [isSubmitting, setIsSubmitting] = useState(false)
    const inputRef = useRef(null)

    // Suggested themes
    const suggestedThemes = [
        { icon: "🏴‍☠️", text: "Pirates" },
        { icon: "🚀", text: "Space Adventure" },
        { icon: "🏰", text: "Medieval Fantasy" },
        { icon: "🧙‍♂️", text: "Magic & Wizardry" },
        { icon: "🦖", text: "Dinosaur Era" },
        { icon: "🕵️", text: "Mystery Detective" },
        { icon: "🧟", text: "Zombie Survival" },
        { icon: "🌊", text: "Underwater World" }
    ]

    // Auto-focus input on mount
    useEffect(() => {
        inputRef.current?.focus()
    }, [])

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!theme.trim()) {
            setError("Please enter a theme name");
            return
        }

        setError("")
        setIsSubmitting(true)

        // Simulate async submission
        setTimeout(() => {
            onSubmit(theme);
            setIsSubmitting(false)
        }, 300)
    }

    const handleThemeClick = (themeText) => {
        setTheme(themeText)
        setError("")
        inputRef.current?.focus()
    }

    const handleClear = () => {
        setTheme("")
        setError("")
        inputRef.current?.focus()
    }

    const handleInputChange = (e) => {
        setTheme(e.target.value)
        if (error) setError("") // Clear error on input
    }

    // Animation variants
    const containerVariants = {
        hidden: { opacity: 0, y: 20 },
        visible: {
            opacity: 1,
            y: 0,
            transition: {
                duration: 0.5,
                when: "beforeChildren",
                staggerChildren: 0.1
            }
        }
    }

    const itemVariants = {
        hidden: { opacity: 0, y: 10 },
        visible: { opacity: 1, y: 0 }
    }

    const chipVariants = {
        hidden: { opacity: 0, scale: 0.8 },
        visible: { opacity: 1, scale: 1 },
        hover: {
            scale: 1.05,
            transition: { duration: 0.2 }
        },
        tap: { scale: 0.95 }
    }

    return (
        <motion.div
            className="theme-input-container"
            variants={containerVariants}
            initial="hidden"
            animate="visible"
        >
            <motion.h2 variants={itemVariants}>
                Generate Your Adventure
            </motion.h2>
            <motion.p variants={itemVariants}>
                Enter a theme for your interactive story
            </motion.p>

            <motion.form onSubmit={handleSubmit} variants={itemVariants}>
                <div className="input-group">
                    <div className="input-wrapper">
                        <input
                            ref={inputRef}
                            type="text"
                            value={theme}
                            onChange={handleInputChange}
                            placeholder="Enter a theme (e.g. pirates, space, medieval...)"
                            className={error ? 'error' : ''}
                            maxLength={50}
                            disabled={isSubmitting}
                            aria-label="Story theme"
                            aria-invalid={!!error}
                            aria-describedby={error ? "theme-error" : undefined}
                        />
                        <AnimatePresence>
                            {theme && !isSubmitting && (
                                <motion.button
                                    type="button"
                                    className="clear-btn"
                                    onClick={handleClear}
                                    initial={{ opacity: 0, scale: 0.8 }}
                                    animate={{ opacity: 1, scale: 1 }}
                                    exit={{ opacity: 0, scale: 0.8 }}
                                    whileHover={{ scale: 1.1 }}
                                    whileTap={{ scale: 0.9 }}
                                    aria-label="Clear input"
                                >
                                    ✕
                                </motion.button>
                            )}
                        </AnimatePresence>
                    </div>

                    <div className="input-meta">
                        <AnimatePresence mode="wait">
                            {error && (
                                <motion.p
                                    id="theme-error"
                                    className="error-text"
                                    initial={{ opacity: 0, x: -10 }}
                                    animate={{ opacity: 1, x: 0 }}
                                    exit={{ opacity: 0, x: -10 }}
                                    transition={{ duration: 0.2 }}
                                >
                                    ⚠️ {error}
                                </motion.p>
                            )}
                        </AnimatePresence>
                        <span className="char-count">
                            {theme.length}/50
                        </span>
                    </div>
                </div>

                <motion.button
                    type="submit"
                    className='generate-btn'
                    disabled={isSubmitting || !theme.trim()}
                    whileHover={{ scale: 1.02, y: -2 }}
                    whileTap={{ scale: 0.98 }}
                    transition={{ duration: 0.2 }}
                >
                    {isSubmitting ? (
                        <span className="btn-content">
                            <span className="spinner"></span>
                            Generating...
                        </span>
                    ) : (
                        <span className="btn-content">
                            ✨ Generate Story
                        </span>
                    )}
                </motion.button>
            </motion.form>

            <motion.div
                className="suggested-themes"
                variants={itemVariants}
            >
                <h3>Popular Themes</h3>
                <div className="theme-chips">
                    {suggestedThemes.map((item, index) => (
                        <motion.button
                            key={index}
                            type="button"
                            className="theme-chip"
                            onClick={() => handleThemeClick(item.text)}
                            variants={chipVariants}
                            whileHover="hover"
                            whileTap="tap"
                            disabled={isSubmitting}
                            aria-label={`Use ${item.text} theme`}
                        >
                            <span className="chip-icon">{item.icon}</span>
                            <span className="chip-text">{item.text}</span>
                        </motion.button>
                    ))}
                </div>
            </motion.div>
        </motion.div>
    )
}

export default ThemeInput;