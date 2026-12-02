# Changelog

All notable changes to the Employee Scheduler project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-01

### ✨ Added
- Added a Notes & To-Do tab with employee notes, monthly notes, and persistent tasks.
- Added a weekly staff-coverage report with staffed/uncovered intervals and hours summaries.
- Added employee charts for monthly hours, shift distribution, and weekly trends.

### 🎨 Improved
- Split the application into focused UI, schedule, data, and reporting modules.
- Schedule tabs now reveal their content with a fade-in after selection.

## [1.0.8] - 2026-07-22

### ✨ Added
- **Schedule Week View Tab**
  - Added a new `Schedule (Week View)` tab positioned alongside the monthly view
  - Displays one full week of scheduled shifts in a compact, weekly layout
  - Preserves the same shift editing interactions and dialog behavior as the month view

- **Preset Shift Loading in the Day Editor**
  - Added a second preset selector directly below `Employee:` and above `Start Time:`
  - This new dropdown loads the same saved shift presets as the preset manager section
  - Makes preset reuse faster and more discoverable during shift entry

- **Preset Shift Manager UX Improvements**
  - Shift presets are now presented inside a collapsible section with a standard arrow indicator
  - The preset section is collapsed by default to reduce visual clutter
  - Clicking the section header toggles the preset controls open and closed

### 🎨 Improved
- Clarified preset management instructions so first-time users can understand the save workflow more easily
- Reworked preset button labeling and helper copy to make the preset workflow more intuitive
- Kept the preset selector and preset section synchronized so saved presets appear consistently across the dialog

### 🐛 Fixed
- Added validation to prevent saving a preset unless both start and end times are selected
- Added validation to block invalid preset time ranges where the start time is later than the end time
- Added confirmation dialogs before deleting a preset and before overwriting an existing preset name

## [1.0.7] - 2026-05-25

### ✨ Improved
- Adjusted the schedule conflict dialog width for better readability and layout during conflict review

### 🐛 Fixed
- Minor UI adjustment to the schedule conflict popup sizing

## [1.0.6] - 2026-05-25

### ✨ Added
- **Employee Stats Heatmap Visualization**
  - Color-coded weekly hours display showing scheduling intensity per employee
  - Green background for 20-hour target (ideal scheduling)
  - Blue gradient for underscheduled hours (0-20 hrs, deepest at 0)
  - Red gradient for overscheduled hours (20-40 hrs, deepest at 40)
  - Automatic text color adjustment (white/black) for optimal readability

- **Automatic Data Cleanup System**
  - Automatic removal of scheduled shifts older than 6 months
  - Automatic removal of requested days off older than 6 months
  - Cleanup runs on application startup and every save operation
  - Configurable 6-month retention window
  - Supports both legacy string format and new structured date-off formats

### 🐛 Fixed
- **Request Time Off Dialog Issues**
  - Fixed "Invalid date format" error when using DateEntry widgets
  - Corrected request type default value matching combobox options
  - Now properly uses `DateEntry.get_date()` for reliable date parsing
  - Improved error messages for validation failures
  - Fixed duplicate exception handling causing obscured error messages

## [1.0.5] - 2025-10-28

### ✨ Added
- **Store Hour Modification Undo System**
  - Right-click undo button (⟲) for days with store modifications
  - Contextual tooltips showing specific modification type being undone
  - Comprehensive confirmation dialogs with detailed modification information
  - Automatic calendar refresh after modification removal

- **Enhanced Mouse Wheel Scrolling**
  - Fixed mouse wheel scrolling in edit shifts dialog
  - Cross-platform compatibility (Windows MouseWheel + Linux Button-4/5 events)
  - Complete scroll coverage across all shift list widgets
  - Smooth scrolling throughout entire shift content area

- **Transparent Modified Hours Display**
  - Modified hours text now appears as background overlay behind employee shifts
  - Semi-transparent orange background effect for subtle visual indication
  - Enhanced shift text readability with white backgrounds and borders
  - No layout disruption - shifts maintain normal positioning

### 🎨 Improved
- **Store Modification Management**
  - Dynamic right-click menu system that adapts to day context
  - Smart menu button creation based on store modification status
  - Professional purple color scheme for undo functionality
  - Seamless integration with existing calendar interaction system

- **User Experience Enhancements**
  - Mouse wheel now works anywhere in shift list area, not just on scrollbar
  - Modified hours information no longer pushes down employee shift text
  - Improved visual hierarchy with modification info as subtle background
  - Better contrast and readability for all calendar day content

- **Calendar Visual Design**
  - Enhanced layering system for modified hours background display
  - Improved color coding and transparency effects
  - Better separation between store status and shift information
  - Consistent visual treatment across all modification types

### 🔧 Technical
- **Advanced Menu System**
  - `CellMenuManager` enhanced with dynamic button generation
  - Context-aware menu creation based on store modification data
  - Proper timing for menu setup after cell context establishment
  - Efficient widget binding and event handling

- **Scroll Implementation**
  - Comprehensive mouse wheel event binding system
  - Platform-specific event handling for Windows and Linux
  - Recursive widget binding for complete scroll coverage
  - Proper event propagation and conflict prevention

- **Layered Display Architecture**
  - Background overlay system using place() geometry manager
  - Foreground content preservation with enhanced visibility
  - Dynamic background detection and shift styling adjustment
  - Efficient widget layering and positioning

### 🐛 Fixed
- **Mouse Wheel Scrolling Issues**
  - Resolved scrolling only working when hovering over scrollbar
  - Fixed cross-platform compatibility for wheel events
  - Eliminated dead zones where scrolling didn't work
  - Improved responsiveness throughout shift list interface

- **Visual Layout Problems**
  - Fixed modified hours text pushing down employee shift information
  - Resolved layout disruption caused by modification displays
  - Improved text readability in modified hours scenarios
  - Enhanced visual hierarchy and information organization

- **Menu System Timing**
  - Fixed menu button generation timing to ensure proper context
  - Resolved dynamic button creation after cell setup completion
  - Improved menu refresh system for context changes
  - Better integration with existing calendar interaction patterns

### 📝 Documentation
- **Feature Documentation**
  - Comprehensive documentation of undo store modification feature
  - Detailed explanation of transparent background display system
  - Usage guidelines for enhanced mouse wheel functionality
  - Updated user interaction patterns and workflows

## [1.0.4] - 2025-10-28 (Previous Release)
- Comment anchor system for enhanced code navigation
- Font size improvements for navbar buttons
- UI consistency enhancements

## [1.0.3] - 2025-10-27

### ✨ Added
- **Comprehensive Scheduling Validation System**
  - Employee availability checking against day-of-week schedules
  - Time-off request validation for full-day and partial-day requests
  - Shift overlap detection to prevent double-booking
  - Store hours compliance validation
  - Detailed conflict reporting with user override options

- **Professional Tooltip System**
  - 500ms delay hover tooltips for all menu buttons
  - Dark theme styling with professional appearance
  - Descriptive text for Edit, Copy, Paste, and Delete actions
  - Auto-hide functionality with smart positioning

- **Enhanced Copy/Paste Operations**
  - Validation during copy operations with conflict detection
  - Detailed feedback showing conflicts and successful operations
  - Emoji-enhanced status messages for better user experience
  - Smart duplicate detection and skipping

- **2-Column Shift Display Layout**
  - Optimized grid-based layout for better space utilization
  - Time-based sorting of shifts (earliest to latest)
  - Dynamic font sizing based on shift density (6-13pt range)
  - Responsive design that adapts to content

### 🎨 Improved
- **Enhanced User Feedback Dialogs**
  - Professional emoji styling throughout the application
  - Detailed shift listings in copy/paste/delete confirmations
  - Clear conflict descriptions with resolution suggestions
  - Consistent visual design language

- **Modern Dark Theme Enhancements**
  - Professional button styling with hover effects and shadows
  - Improved calendar cell design and spacing
  - Enhanced dialog layouts with better typography
  - Consistent color scheme throughout the application

- **Employee Management**
  - Alphabetical sorting in all employee dropdown menus
  - Case-insensitive sorting for better user experience
  - Consistent employee selection across all dialogs

### 🔧 Technical
- **Centralized Validation Function**
  - `validate_shift_scheduling()` function for consistent validation
  - Supports editing mode with shift exclusion
  - Comprehensive conflict detection and reporting
  - Flexible dialog display options

- **Code Organization**
  - Improved method organization and documentation
  - Enhanced error handling throughout the application
  - Better separation of concerns between UI and business logic
  - Consistent naming conventions and code style

- **Performance Optimizations**
  - Efficient conflict detection algorithms
  - Optimized calendar rendering with better caching
  - Reduced redundant operations in UI updates

### 🐛 Fixed
- **Tooltip System Issues**
  - Resolved event handling conflicts between hover effects and tooltips
  - Fixed method signature mismatches causing callback errors
  - Improved tooltip positioning and cleanup

- **UI Consistency**
  - Fixed font sizing issues in high-density shift days
  - Resolved layout problems with varying shift counts
  - Improved button alignment and spacing

### 📝 Documentation
- **Comprehensive README**
  - Detailed feature documentation with examples
  - Installation and usage instructions
  - Development guidelines and contribution info
  - Professional project presentation

- **Code Documentation**
  - Enhanced inline comments and docstrings
  - Clear function and method documentation
  - Usage examples for complex features

## [1.0.2] - 2025-10-XX (Previous Release)
- Store hours integration
- Basic UI improvements
- Initial dark mode implementation

## [1.0.1] - 2025-10-XX (Previous Release)
- Core scheduling functionality
- Employee management features
- Basic calendar interface

## [1.0.0] - 2025-XX-XX (Initial Release)
- Initial employee scheduling application
- Basic shift management
- Employee profiles and availability