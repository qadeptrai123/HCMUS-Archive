// Alternative approach - keeping sidebar always mounted but hidden
// This would go in AppLayout.jsx if you prefer this approach

return (
  <div className="min-h-screen w-full bg-[#F3F4F6]">
    <Navbar onMenuClick={() => setMenuOpen(!menuOpen)} />
    
    {/* Sidebar - always mounted but conditionally visible */}
    <div style={{ display: menuOpen ? 'block' : 'none' }}>
      <Sidebar onClose={() => setMenuOpen(false)} />
    </div>
    
    <main className="max-w-md mx-auto pt-0 pb-4 px-4">
      {children}
    </main>
  </div>
);
