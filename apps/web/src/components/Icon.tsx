import {
  Activity, BarChart3, BookOpen, Boxes, Brain, Building2, ClipboardCheck, Cloud, Code, Cpu, Database, Factory, FileText, Gauge, GitBranch, GraduationCap,
  HardDrive, History, Landmark, Layers, LayoutDashboard, LifeBuoy, ListTree, Lock, Map, MessagesSquare, Mountain, Network, Plug, Rocket, Scale, Server,
  Share2, ShieldAlert, ShieldCheck, Siren, TrendingUp, Users, Waypoints, Workflow, Circle, type LucideIcon,
} from "lucide-react";

export const ICONS: Record<string, LucideIcon> = {
  Activity, BarChart3, BookOpen, Boxes, Brain, Building2, ClipboardCheck, Cloud, Code, Cpu, Database, Factory, FileText, Gauge, GitBranch, GraduationCap,
  HardDrive, History, Landmark, Layers, LayoutDashboard, LifeBuoy, ListTree, Lock, Map, MessagesSquare, Mountain, Network, Plug, Rocket, Scale, Server,
  Share2, ShieldAlert, ShieldCheck, Siren, TrendingUp, Users, Waypoints, Workflow,
};

export function Icon({ name, size = 16, className }: { name: string; size?: number; className?: string }) {
  const C = ICONS[name] ?? Circle;
  return <C size={size} className={className} aria-hidden />;
}
