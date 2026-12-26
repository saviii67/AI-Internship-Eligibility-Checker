document.addEventListener("DOMContentLoaded", () => {
  const menuButton = document.querySelector(".menu-toggle");
  const navigation = document.querySelector("#primary-nav");
  if (menuButton && navigation) {
    menuButton.addEventListener("click", () => {
      const expanded = menuButton.getAttribute("aria-expanded") === "true";
      menuButton.setAttribute("aria-expanded", String(!expanded));
      navigation.classList.toggle("nav-open", !expanded);
    });
  }

  const samples = {
    eligible: {
      name: "Asha Sample",
      domain: "Computer Science",
      cgpa: "8.2",
      year: "3",
      backlogs: "0",
      program_id: "ai-ml",
      skills: ["Python", "Machine Learning", "Statistics", "SQL", "Data Visualization", "JavaScript", "React"],
      has_experience: true,
    },
    improve: {
      name: "Ravi Sample",
      domain: "Mechanical Engineering",
      cgpa: "5.8",
      year: "1",
      backlogs: "3",
      program_id: "ai-ml",
      skills: ["Python"],
      has_experience: false,
    },
  };
  document.querySelectorAll("[data-profile]").forEach((button) => {
    button.addEventListener("click", () => {
      const profile = samples[button.dataset.profile];
      if (!profile) return;
      for (const field of ["name", "domain", "cgpa", "year", "backlogs", "program_id"]) {
        const element = document.getElementById(field);
        if (element) element.value = profile[field];
      }
      document.querySelectorAll('input[name="skills"]').forEach((input) => {
        input.checked = profile.skills.includes(input.value);
      });
      const experience = document.querySelector('input[name="has_experience"]');
      if (experience) experience.checked = profile.has_experience;
      document.getElementById("name")?.focus();
    });
  });

  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });

  const showForm = document.querySelector("[data-show-program-form]");
  if (showForm) {
    showForm.addEventListener("click", () => {
      const target = document.querySelector("#program-form");
      if (target) {
        target.hidden = false;
        target.scrollIntoView({ behavior: "smooth", block: "start" });
        target.querySelector("input[name='name']")?.focus();
      } else {
        window.location.assign(`${window.location.pathname}?add=1#program-form`);
      }
    });
  }
});
