package dev.ccfoundation.web

import android.app.Activity
import android.os.Bundle

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        RoyUI.init(this)
        b_top()
    }

    fun b_top(): Any? {
        b_home_screen()
        return null
    }

    fun b_service(name: Any?, price: Any?, blurb: Any?): Any? {
        var d: Any? = Roy.dict()
        Roy.setAt(d, "name", name)
        Roy.setAt(d, "price", price)
        Roy.setAt(d, "text", blurb)
        return d
    }

    fun b_services(): Any? {
        var out: Any? = Roy.list()
        Roy.push(out, b_service("Web Development", "from ${'$'}20", "A fast, modern website for your business, built to bring in customers while you sleep."))
        Roy.push(out, b_service("Graphic Design", "from ${'$'}10", "Logos, posts and graphics that make your business look professional."))
        Roy.push(out, b_service("Digital Marketing", "from ${'$'}20/month", "Reach more customers with campaigns that bring real enquiries."))
        Roy.push(out, b_service("Academic Projects", "from ${'$'}20", "Final year and semester projects, built and explained, ready to submit."))
        Roy.push(out, b_service("App UI/UX Design", "from ${'$'}20", "Clean app screens that are easy to use and look great."))
        Roy.push(out, b_service("SEO Services", "from ${'$'}20/month", "Your website metadata and keywords optimized, and listed on Google Search Console, so it shows on Google."))
        Roy.push(out, b_service("Video Editing", "from ${'$'}15", "Clean, sharp video edits for your business and social media."))
        Roy.push(out, b_service("AI Automation", "Custom", "Automate the repetitive work in your business with AI."))
        return out
    }

    fun b_service_names(): Any? {
        var names: Any? = Roy.list()
        for (svc in Roy.iter(b_services())) {
            Roy.push(names, Roy.asText(Roy.at(svc, "name")))
        }
        return names
    }

    fun b_home_screen(): Any? {
        RoyUI.screen("CC Foundation Web")
        RoyUI.image("logo")
        RoyUI.heading("CC Foundation Web")
        RoyUI.text("Websites, online stores and SEO for small businesses worldwide.")
        RoyUI.heading("Services")
        for (svc in Roy.iter(b_services())) {
            RoyUI.card(Roy.asText(Roy.at(svc, "name")), Roy.asText(Roy.at(svc, "text")), Roy.asText(Roy.at(svc, "price")))
        }
        RoyUI.button("Start a project", { b_start_screen() })
        RoyUI.button("Visit ccfoundationweb.dev", { b_visit_site() })
        RoyUI.show()
        return null
    }

    fun b_start_screen(): Any? {
        RoyUI.screen("Start a project")
        RoyUI.text("Tell us about your project. Start with your full name and email.")
        RoyUI.input("name", "Full name")
        RoyUI.input("email", "Email address")
        RoyUI.choice("service", b_service_names())
        RoyUI.input("message", "What do you need?")
        RoyUI.button("Send enquiry", { b_send_enquiry() })
        RoyUI.button("Back to home", { b_home_screen() })
        RoyUI.show()
        return null
    }

    fun b_send_enquiry(): Any? {
        var name: Any? = RoyUI.value("name")
        var email: Any? = RoyUI.value("email")
        if (Roy.truthy(Roy.eq(Roy.len(name), 0L))) {
            RoyUI.toast("Please write your full name.")
            return null
        }
        if (Roy.truthy((Roy.truthy(Roy.eq(Roy.len(email), 0L)) || Roy.truthy(Roy.eq(Roy.find(email, "@"), Roy.neg(1L)))))) {
            RoyUI.toast("Please write a valid email address.")
            return null
        }
        RoyUI.screen("Thank you")
        RoyUI.text(Roy.plus(Roy.plus("Thank you, ", name), ". Your enquiry is noted on this phone."))
        RoyUI.text("To reach us for real, open the portal at ccfoundationweb.dev.")
        RoyUI.button("Open the portal", { b_visit_site() })
        RoyUI.button("Back to home", { b_home_screen() })
        RoyUI.show()
        return null
    }

    fun b_visit_site(): Any? {
        RoyUI.open("https://ccfoundationweb.dev")
        return null
    }
}
