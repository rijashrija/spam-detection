import React from "react";
import { Link,useNavigate  } from "react-router";
import groupImage from './Group 484.png';
function Header() {
  const handleClick = (id) => {
    const element = document.getElementById(id);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth' });
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('isAuthenticated');
    window.location.href = '/'; 
          console.log(groupImage);

  };
  const navigate = useNavigate();
  const navigateToSection = (sectionId) => {
  if (window.location.pathname === "/") {
    
    const element = document.getElementById(sectionId);
    if (element) {
      element.scrollIntoView({ behavior: "smooth" });
    }
  } else {
    
    navigate(`/#${sectionId}`);
  }
};

  const styles = {
    wrapper: {
      width: "100%",
      overflowX: "hidden", 
    },
    header: {
      width: "100%",
      maxWidth: "1400px", 
      margin: "0 auto",
      display: "flex",
      justifyContent: "space-between",
      alignItems: "center",
      padding: "16px 48px", 
      backgroundColor: "#ffffff",
      boxShadow: "0 2px 8px rgba(0, 0, 0, 0.1)",
      boxSizing: "border-box",
    },
    logoContainer: {
      display: "flex",
      alignItems: "center",
      gap: "10px",
    },
    logoIcon: {
      width: "30px",
      height: "30px",
      fill: "#2563eb",
    },
    logoText: {
      fontSize: "26px",
      fontWeight: "bold",
      color: "#2563eb",
      whiteSpace: "nowrap",
    },
    nav: {
      display: "flex",
      gap: "30px",
      flexWrap: "wrap",
      alignItems: "center",
    },
    link: {
      color: "#374151",
      textDecoration: "none",
      fontWeight: "500",
      fontSize: "16px",
      transition: "color 0.3s ease",
      whiteSpace: "nowrap",
    },
    linkHover: {
      color: "#2563eb",
    },
    logoutButton: {
      background: "none",
      border: "none",
      color: "#374151",
      fontWeight: "500",
      fontSize: "16px",
      cursor: "pointer",
      padding: 0,
      fontFamily: "inherit",
      transition: "color 0.3s ease",
    }
  };

  const handleHover = (e, hover) => {
    e.target.style.color = hover ? styles.linkHover.color : styles.link.color;
  };

  const handleLogoutHover = (e, hover) => {
    e.target.style.color = hover ? styles.linkHover.color : styles.link.color;
  };

  return (
    <div style={styles.wrapper}>
      <header style={styles.header}>
        
        <div style={styles.logoContainer}>
         
          <img src={groupImage} alt="logo" width="80" />
          <span style={styles.logoText}>SpamGuard</span>
        </div>

        
        {localStorage.getItem('isAuthenticated') && (
          <nav style={styles.nav}>
            <Link 
              to="/analyser"
              style={styles.link}
              onMouseOver={e => handleHover(e, true)}
              onMouseOut={e => handleHover(e, false)}
            >
              Analyze
            </Link>
            
            <Link
  to="/"
  style={styles.link}
  onClick={(e) => {
    e.preventDefault();
    navigateToSection("features");
  }}
  onMouseOver={(e) => handleHover(e, true)}
  onMouseOut={(e) => handleHover(e, false)}
>
  Features
</Link>

<Link
  to="/"
  style={styles.link}
  onClick={(e) => {
    e.preventDefault();
    navigateToSection("how-it-works");
  }}
  onMouseOver={(e) => handleHover(e, true)}
  onMouseOut={(e) => handleHover(e, false)}
>
  How It Works
</Link>

            <button
              style={styles.logoutButton}
              onClick={handleLogout}
              onMouseOver={e => handleLogoutHover(e, true)}
              onMouseOut={e => handleLogoutHover(e, false)}
            >
              Logout
            </button>
          </nav>
        )}
      </header>
    </div>
  );
}

export default Header;