"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import Cookies from "js-cookie";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { api } from "@/lib/api";
import { useUser } from "@/hooks/useAuth";
import { User, Lock, Shield, Save } from "lucide-react";

export default function ProfilePage() {
  const router = useRouter();
  const { user, isLoading, fetchUser, setUser } = useUser();
  const [activeTab, setActiveTab] = useState("profile");

  // Profile form
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [saving, setSaving] = useState(false);

  // Password form
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [passwordSaving, setPasswordSaving] = useState(false);

  useEffect(() => {
    const token = Cookies.get("access_token");
    if (!token) { router.push("/login"); return; }
    fetchUser();
  }, [router, fetchUser]);

  useEffect(() => {
    if (user) {
      setFirstName(user.first_name || "");
      setLastName(user.last_name || "");
    }
  }, [user]);

  const handleUpdateProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const { data } = await api.patch("/v1/auth/me", { first_name: firstName, last_name: lastName });
      setUser(data);
      alert("Profile updated!");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Update failed");
    } finally { setSaving(false); }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setPasswordSaving(true);
    try {
      await api.post("/v1/auth/change-password", { current_password: currentPassword, new_password: newPassword });
      setCurrentPassword(""); setNewPassword("");
      alert("Password changed!");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Password change failed");
    } finally { setPasswordSaving(false); }
  };

  if (isLoading) return <div className="max-w-4xl mx-auto px-4 py-8">Loading...</div>;
  if (!user) return null;

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold mb-6">Profile</h1>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Info Card */}
        <Card className="bg-card h-fit">
          <CardContent className="p-6 text-center">
            <div className="w-20 h-20 rounded-full bg-primary/10 flex items-center justify-center mx-auto mb-4">
              <User className="h-10 w-10 text-primary" />
            </div>
            <h2 className="text-lg font-semibold">{user.full_name}</h2>
            <p className="text-sm text-muted-foreground">{user.email}</p>
            <div className="mt-4 pt-4 border-t border-border">
              <p className="text-sm text-muted-foreground">Balance</p>
              <p className="text-xl font-bold">${user.usdt_balance?.toFixed(2)} USDT</p>
            </div>
          </CardContent>
        </Card>

        {/* Forms */}
        <div className="lg:col-span-2">
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="mb-4">
              <TabsTrigger value="profile">
                <User className="h-4 w-4 mr-1" /> Profile
              </TabsTrigger>
              <TabsTrigger value="security">
                <Lock className="h-4 w-4 mr-1" /> Security
              </TabsTrigger>
              <TabsTrigger value="2fa">
                <Shield className="h-4 w-4 mr-1" /> 2FA
              </TabsTrigger>
            </TabsList>

            <TabsContent value="profile">
              <Card className="bg-card">
                <CardHeader><CardTitle>Edit Profile</CardTitle></CardHeader>
                <CardContent>
                  <form onSubmit={handleUpdateProfile} className="space-y-4">
                    <div className="grid grid-cols-2 gap-3">
                      <div>
                        <label className="text-sm font-medium mb-1 block">First Name</label>
                        <Input value={firstName} onChange={(e) => setFirstName(e.target.value)} />
                      </div>
                      <div>
                        <label className="text-sm font-medium mb-1 block">Last Name</label>
                        <Input value={lastName} onChange={(e) => setLastName(e.target.value)} />
                      </div>
                    </div>
                    <div>
                      <label className="text-sm font-medium mb-1 block">Email</label>
                      <Input value={user.email} disabled className="bg-muted" />
                    </div>
                    <Button type="submit" disabled={saving}>
                      <Save className="h-4 w-4 mr-2" />
                      {saving ? "Saving..." : "Save Changes"}
                    </Button>
                  </form>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="security">
              <Card className="bg-card">
                <CardHeader><CardTitle>Change Password</CardTitle></CardHeader>
                <CardContent>
                  <form onSubmit={handleChangePassword} className="space-y-4">
                    <div>
                      <label className="text-sm font-medium mb-1 block">Current Password</label>
                      <Input type="password" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} required />
                    </div>
                    <div>
                      <label className="text-sm font-medium mb-1 block">New Password</label>
                      <Input type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} required minLength={6} />
                    </div>
                    <Button type="submit" disabled={passwordSaving}>
                      {passwordSaving ? "Changing..." : "Change Password"}
                    </Button>
                  </form>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="2fa">
              <Card className="bg-card">
                <CardHeader><CardTitle>Two-Factor Authentication</CardTitle></CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground mb-4">
                    Two-factor authentication adds an extra layer of security to your account.
                  </p>
                  {user.totp_enabled ? (
                    <div>
                      <p className="text-sm text-green-400 mb-3">2FA is currently enabled</p>
                      <Button variant="outline" onClick={() => alert("Use API to disable 2FA with verification code")}>
                        Disable 2FA
                      </Button>
                    </div>
                  ) : (
                    <div>
                      <p className="text-sm text-muted-foreground mb-3">2FA is currently disabled</p>
                      <Button onClick={() => alert("Use API to setup 2FA - generates QR code")}>
                        Enable 2FA
                      </Button>
                    </div>
                  )}
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>
      </div>
    </div>
  );
}
