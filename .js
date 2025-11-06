// backend/sendEmail.js
import nodemailer from "nodemailer";

// Example: Using Gmail SMTP for testing
export async function sendEmail({ receiver_email, subject, body_text }) {
  const transporter = nodemailer.createTransport({
    service: "gmail",
    auth: {
      user: process.env.EMAIL_USER, // your email
      pass: process.env.EMAIL_PASS  // your app password
    }
  });

  const info = await transporter.sendMail({
    from: process.env.EMAIL_USER,
    to: receiver_email,
    subject,
    text: body_text
  });

  // For services like Mailtrap, you can get a preview URL
  return {
    previewUrl: info.previewUrl || null
  };
}

// Lambda / API handler
export async function POST(req) {
  try {
    const { receiver_email, subject, body_text } = await req.json();

    if (!receiver_email || !subject || !body_text) {
      return new Response(JSON.stringify({
        success: false,
        error: "Missing required fields"
      }), { status: 400, headers: { "Content-Type": "application/json" } });
    }

    const result = await sendEmail({ receiver_email, subject, body_text });

    return new Response(JSON.stringify({
      success: true,
      message: "Email sent successfully!",
      previewUrl: result.previewUrl
    }), { status: 200, headers: { "Content-Type": "application/json" } });

  } catch (err) {
    console.error(err);
    return new Response(JSON.stringify({
      success: false,
      error: err.message || "Internal server error"
    }), { status: 500, headers: { "Content-Type": "application/json" } });
  }
}
