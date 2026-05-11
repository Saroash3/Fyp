import { NextResponse } from "next/server"
import { getSession } from "@/lib/session"
import User from "@/models/User"
import dbConnect from "@/lib/mongodb"

export async function GET() {
  try {
    const session = await getSession()
    if (!session || !session.userId) {
      return NextResponse.json({ user: null })
    }

    await dbConnect()
    const user = await User.findById(session.userId).select("-password")

    if (!user) {
      return NextResponse.json({ user: null })
    }

    return NextResponse.json({
      user: {
        id: user._id.toString(),
        name: user.name,
        email: user.email,
        role: user.role,
      },
    })
  } catch (error) {
    console.error("Session fetch error:", error)
    return NextResponse.json({ user: null })
  }
}
