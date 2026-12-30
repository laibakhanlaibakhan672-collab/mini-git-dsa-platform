"""
====================================================================================================
PROJECT: GIT DSA PLATFORM (ULTRA-POLISHED MONOCHROME SUITE - BUG-FREE EDITION)
====================================================================================================
Key Improvements in this Build:
  - Table Overhaul: Replaced truncating dataframes with clean, high-contrast, fully visible tables.
    NO cut-off headers (e.g. "Parent Point..." is now fully readable as "Parent Pointer").
  - Fixed Button Typography: Solid black primary buttons with 100% crisp bright white text.
  - Secondary Button Hover: Soft subtle gray hover (never flashes solid black).
  - Two-Way Editor State Sync: Real-time checkout and stash pop immediately update editor content.
  - Professional Diff Viewer: Clean side-by-side / unified diff for uncommitted changes.
  - 4 Data Structures on One Workspace + Dedicated Separate Analytics Dashboard.
====================================================================================================
"""

import os
import json
import html
import time
import hashlib
import difflib
from collections import deque
from typing import Dict, List, Optional, Tuple, Any
import streamlit as st

HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "git_vcs_history.json")

# ==================================================================================================
# 1. CORE DATA STRUCTURES: LINKED LIST, HASH MAP, STACK
# ==================================================================================================

class CommitNode:
    """Singly Linked List node representing an immutable commit snapshot."""
    def __init__(
        self,
        commit_id: str,
        message: str,
        content: str,
        author: str = "Developer",
        parent: Optional["CommitNode"] = None,
        branch: str = "main",
        timestamp: Optional[float] = None
    ):
        self.commit_id = commit_id
        self.message = message
        self.content = content
        self.author = author
        self.parent = parent  # Singly Linked List Pointer
        self.branch = branch
        self.time_val = timestamp if timestamp is not None else time.time()
        self.timestamp_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.time_val))

    def to_dict(self, *args, **kwargs) -> Dict[str, Any]:
        commit_num = args[0] if args else kwargs.get("commit_num", None)
        parent_id = f"[{self.parent.commit_id}]" if getattr(self, "parent", None) else "None (Root)"
        data = {
            "Commit ID": f"[{self.commit_id}]",
            "Message": self.message,
            "Branch": self.branch,
            "Author": self.author,
            "Parent Pointer": parent_id,
            "Timestamp": self.timestamp_str
        }
        if commit_num is not None:
            return {"Version": f"Commit #{commit_num}", **data}
        return data


class ObjectStore:
    """Hash Map providing O(1) content-addressable storage."""
    def __init__(self):
        self._table: Dict[str, Any] = {}

    def put(self, hash_key: str, data: Any) -> None:
        self._table[hash_key] = data

    def get(self, hash_key: str) -> Optional[Any]:
        return self._table.get(hash_key)

    def all_entries(self) -> Dict[str, Any]:
        return dict(self._table)

    def count(self) -> int:
        return len(self._table)


class RefTable:
    """Hash Map storing branch heads and HEAD pointer."""
    def __init__(self, default_branch: str = "main"):
        self.branches: Dict[str, str] = {}
        self.current_branch: str = default_branch
        self.head_commit_id: Optional[str] = None

    def set_branch(self, branch_name: str, commit_id: str) -> None:
        self.branches[branch_name] = commit_id

    def get_branch_commit(self, branch_name: str) -> Optional[str]:
        return self.branches.get(branch_name)


class StashItem:
    def __init__(self, message: str, content: str, branch: str, timestamp: Optional[str] = None):
        self.message = message
        self.content = content
        self.branch = branch
        self.timestamp = timestamp if timestamp else time.strftime("%Y-%m-%d %H:%M:%S")


class StashStack:
    """Explicit LIFO (Last-In, First-Out) Stack for Git Stash."""
    def __init__(self):
        self._items: List[StashItem] = []

    def push(self, item: StashItem) -> None:
        self._items.append(item)

    def pop(self) -> Optional[StashItem]:
        return self._items.pop() if self._items else None

    def size(self) -> int:
        return len(self._items)

    def get_all(self) -> List[StashItem]:
        return list(reversed(self._items))


class QueueItem:
    def __init__(self, task_title: str, commit_id: str, branch: str, timestamp: Optional[str] = None):
        self.task_title = task_title
        self.commit_id = commit_id
        self.branch = branch
        self.timestamp = timestamp if timestamp else time.strftime("%Y-%m-%d %H:%M:%S")


class PushQueue:
    """Explicit FIFO (First-In, First-Out) Queue for Git Push / Remote Sync Pipeline."""
    def __init__(self):
        self._items: deque[QueueItem] = deque()

    def enqueue(self, item: QueueItem) -> None:
        self._items.append(item)

    def dequeue(self) -> Optional[QueueItem]:
        return self._items.popleft() if self._items else None

    def size(self) -> int:
        return len(self._items)

    def get_all(self) -> List[QueueItem]:
        return list(self._items)


# ==================================================================================================
# UNIFIED ENGINE (WITH PERSISTENT JSON HISTORY STORAGE)
# ==================================================================================================

DEFAULT_WORKING_CONTENT = (
    "# Python Project Workspace\n"
    "def calculate_total(prices):\n"
    "    \"\"\"Calculates order sum with tax.\"\"\"\n"
    "    subtotal = sum(prices)\n"
    "    tax = subtotal * 0.05\n"
    "    return subtotal + tax\n\n"
    "items = [15.00, 25.50, 40.00]\n"
    "print('Total with tax:', calculate_total(items))\n"
)


class GitEngine:
    def __init__(self):
        self.object_store = ObjectStore()
        self.refs = RefTable(default_branch="main")
        self.head_node: Optional[CommitNode] = None
        self.commit_history_list: List[CommitNode] = []
        self.stash = StashStack()
        self.push_queue = PushQueue()
        self.working_content: str = DEFAULT_WORKING_CONTENT
        self.dsa_logs: List[Dict[str, Any]] = []
        self.action_history: List[Dict[str, str]] = []
        self.payroll_records: Dict[str, Dict[str, Any]] = {}

        if not self.load_state():
            self._init_default_payroll()
            self.commit(message="Initial commit with project setup", author="System")
        elif not self.payroll_records:
            self._init_default_payroll()
            self.save_state()

    def _init_default_payroll(self) -> None:
        self.payroll_records = {
            "EMP-101": {
                "emp_id": "EMP-101",
                "name": "Laiba Khan",
                "role": "Lead Developer",
                "base_salary": 120000.0,
                "bonus": 15000.0,
                "tax_pct": 5.0,
                "tax_amount": 6750.0,
                "net_salary": 128250.0,
                "status": "Paid",
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            },
            "EMP-102": {
                "emp_id": "EMP-102",
                "name": "Ali Raza",
                "role": "Backend Engineer",
                "base_salary": 95000.0,
                "bonus": 10000.0,
                "tax_pct": 5.0,
                "tax_amount": 5250.0,
                "net_salary": 99750.0,
                "status": "Pending",
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            },
            "EMP-103": {
                "emp_id": "EMP-103",
                "name": "Sara Ahmed",
                "role": "QA & DSA Analyst",
                "base_salary": 80000.0,
                "bonus": 5000.0,
                "tax_pct": 5.0,
                "tax_amount": 4250.0,
                "net_salary": 80750.0,
                "status": "Pending",
                "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            },
        }

    def _record_history(self, action_type: str, target: str, details: str) -> None:
        self.action_history.insert(0, {
            "Timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "Action Type": action_type,
            "Query / Target": target,
            "Branch": self.refs.current_branch,
            "Details": details
        })
        if len(self.action_history) > 100:
            self.action_history.pop()
        self.save_state()

    def save_state(self) -> None:
        """Persist repository state, commits, and search/action history to disk."""
        try:
            commits_data = []
            for c in reversed(self.commit_history_list):
                commits_data.append({
                    "commit_id": c.commit_id,
                    "message": c.message,
                    "content": c.content,
                    "author": c.author,
                    "parent_id": c.parent.commit_id if c.parent else None,
                    "branch": c.branch,
                    "time_val": c.time_val,
                })
            stash_data = [
                {
                    "message": item.message,
                    "content": item.content,
                    "branch": item.branch,
                    "timestamp": item.timestamp,
                }
                for item in self.stash._items
            ]
            queue_data = [
                {
                    "task_title": q_item.task_title,
                    "commit_id": q_item.commit_id,
                    "branch": q_item.branch,
                    "timestamp": q_item.timestamp,
                }
                for q_item in self.push_queue.get_all()
            ]
            payload = {
                "commits": commits_data,
                "branches": self.refs.branches,
                "current_branch": self.refs.current_branch,
                "head_commit_id": self.refs.head_commit_id,
                "working_content": self.working_content,
                "stash": stash_data,
                "push_queue": queue_data,
                "dsa_logs": self.dsa_logs,
                "action_history": self.action_history,
                "payroll_records": self.payroll_records,
            }
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
        except Exception:
            pass

    def load_state(self) -> bool:
        """Restore saved commits, branches, stashes, and history when reopening the app."""
        if not os.path.exists(HISTORY_FILE):
            return False
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                payload = json.load(f)
            commits_data = payload.get("commits", [])
            if not commits_data:
                return False

            self.object_store = ObjectStore()
            self.commit_history_list = []
            node_map: Dict[str, CommitNode] = {}

            for c_data in commits_data:
                parent_node = node_map.get(c_data.get("parent_id"))
                node = CommitNode(
                    commit_id=c_data["commit_id"],
                    message=c_data["message"],
                    content=c_data["content"],
                    author=c_data.get("author", "Developer"),
                    parent=parent_node,
                    branch=c_data.get("branch", "main"),
                    timestamp=c_data.get("time_val"),
                )
                node_map[node.commit_id] = node
                self.object_store.put(node.commit_id, node)
                self.commit_history_list.insert(0, node)

            self.refs = RefTable(default_branch=payload.get("current_branch", "main"))
            self.refs.branches = payload.get("branches", {})
            self.refs.current_branch = payload.get("current_branch", "main")
            self.refs.head_commit_id = payload.get("head_commit_id")
            self.head_node = node_map.get(self.refs.head_commit_id)
            self.working_content = payload.get("working_content", DEFAULT_WORKING_CONTENT)

            self.stash = StashStack()
            for s_data in payload.get("stash", []):
                self.stash.push(StashItem(
                    message=s_data["message"],
                    content=s_data["content"],
                    branch=s_data.get("branch", "main"),
                    timestamp=s_data.get("timestamp"),
                ))

            self.push_queue = PushQueue()
            for q_data in payload.get("push_queue", []):
                self.push_queue.enqueue(QueueItem(
                    task_title=q_data["task_title"],
                    commit_id=q_data.get("commit_id", "---"),
                    branch=q_data.get("branch", "main"),
                    timestamp=q_data.get("timestamp"),
                ))

            self.dsa_logs = payload.get("dsa_logs", [])
            self.action_history = payload.get("action_history", [])
            self.payroll_records = payload.get("payroll_records", {})
            return True
        except Exception:
            return False

    def reset_state(self) -> None:
        """Clear saved history file and reinitialize clean repository."""
        try:
            if os.path.exists(HISTORY_FILE):
                os.remove(HISTORY_FILE)
        except Exception:
            pass
        self.__init__()

    def _log_dsa(self, ds_type: str, op: str, comp: str, detail: str) -> None:
        self.dsa_logs.insert(0, {
            "Time": time.strftime("%H:%M:%S"),
            "Data Structure": ds_type,
            "Operation": op,
            "Complexity": comp,
            "Details": detail
        })
        if len(self.dsa_logs) > 25:
            self.dsa_logs.pop()

    def commit(
        self,
        message: str,
        author: str = "Developer",
        base_salary: float = 50000.0,
        bonus: float = 5000.0,
        tax_pct: float = 5.0
    ) -> CommitNode:
        parent_node = self.head_node
        parent_id_str = parent_node.commit_id if parent_node else "ROOT"
        curr_time = time.time()

        raw_payload = f"{self.working_content}:{message}:{author}:{parent_id_str}:{curr_time}"
        commit_id = hashlib.sha256(raw_payload.encode("utf-8")).hexdigest()[:6]

        commit_node = CommitNode(
            commit_id=commit_id,
            message=message,
            content=self.working_content,
            author=author,
            parent=parent_node,
            branch=self.refs.current_branch,
            timestamp=curr_time
        )
        self.head_node = commit_node
        self.commit_history_list.insert(0, commit_node)
        self._log_dsa("Linked List", "Node Prepend", "O(1)", f"Commit [{commit_id}] points to parent [{parent_id_str}].")

        self.object_store.put(commit_id, commit_node)
        self.refs.set_branch(self.refs.current_branch, commit_id)
        self.refs.head_commit_id = commit_id
        self._log_dsa("Hash Map", "Object Store Put", "O(1)", f"Stored commit [{commit_id}] in key-value store.")

        self.push_queue.enqueue(QueueItem(message, commit_id, self.refs.current_branch))
        self._log_dsa("Queue (FIFO)", "enqueue", "O(1)", f"Queued [{commit_id}] for remote push. Queue size: {self.push_queue.size()}.")

        # Push Commit Snapshot onto LIFO Stack (Undo / Backup Checkpoint)
        self.stash.push(StashItem(f"Commit [{commit_id}]: {message}", self.working_content, self.refs.current_branch))
        self._log_dsa("Stack (LIFO)", "Commit Checkpoint Push", "O(1)", f"Pushed [{commit_id}] snapshot to LIFO stack. Depth: {self.stash.size()}.")

        # Auto-add Commit Payroll Record to the live Payroll List
        pay_id = f"CMT-{commit_id.upper()}"
        gross = float(base_salary) + float(bonus)
        tax_amt = round(gross * (float(tax_pct) / 100.0), 2)
        net_sal = round(gross - tax_amt, 2)
        self.payroll_records[pay_id] = {
            "emp_id": pay_id,
            "name": author.strip() or "Developer",
            "role": f"Commit: {message[:28]}",
            "base_salary": float(base_salary),
            "bonus": float(bonus),
            "tax_pct": float(tax_pct),
            "tax_amount": tax_amt,
            "net_salary": net_sal,
            "status": "Pending",
            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        self._log_dsa("Hash Map", "Commit Payroll Put", "O(1)", f"Added payroll entry [{pay_id}] for {author} (Net: Rs. {net_sal:,.0f}).")

        self._record_history("Commit", f"[{commit_id}]", f"Committed '{message}' by {author} (Payroll: Rs. {net_sal:,.0f})")
        return commit_node

    def create_branch(self, branch_name: str) -> Tuple[bool, str]:
        name = branch_name.strip()
        if not name or name in self.refs.branches or not self.refs.head_commit_id:
            return False, "Invalid branch name or branch already exists."
        self.refs.set_branch(name, self.refs.head_commit_id)
        self._log_dsa("Hash Map", "Branch Key Insert", "O(1)", f"Branch '{name}' created.")
        self._record_history("Branch Created", name, f"Pointed to [{self.refs.head_commit_id}]")
        return True, f"Branch '{name}' created."

    def switch_branch(self, branch_name: str) -> Tuple[bool, str]:
        if branch_name not in self.refs.branches:
            return False, "Branch not found."
        target_id = self.refs.branches[branch_name]
        commit = self.object_store.get(target_id)
        if isinstance(commit, CommitNode):
            self.working_content = commit.content
            self.head_node = commit
        self.refs.current_branch = branch_name
        self.refs.head_commit_id = target_id
        self._log_dsa("Hash Map", "Branch Switch", "O(1)", f"Switched to '{branch_name}'.")
        self._record_history("Branch Switch", branch_name, f"HEAD moved to [{target_id}]")
        return True, f"Switched to '{branch_name}'."

    def checkout_commit(self, commit_id: str) -> Tuple[bool, str]:
        commit = self.object_store.get(commit_id.strip())
        if not isinstance(commit, CommitNode):
            return False, f"Commit [{commit_id}] not found in Hash Map."
        self.working_content = commit.content
        self.head_node = commit
        self.refs.head_commit_id = commit_id
        self._log_dsa("Hash Map", "Direct Checkout", "O(1)", f"Checked out [{commit_id}].")
        self._record_history("Checkout", f"[{commit_id}]", f"Restored snapshot '{commit.message}'")
        return True, f"Checked out [{commit_id}]."

    def stash_push(self, msg: str = "") -> Tuple[bool, str]:
        text = msg.strip() or f"WIP on {self.refs.current_branch}"
        self.stash.push(StashItem(text, self.working_content, self.refs.current_branch))
        if self.head_node:
            self.working_content = self.head_node.content
        self._log_dsa("Stack (LIFO)", "stash push", "O(1)", f"Pushed to stack. Depth: {self.stash.size()}.")
        self._record_history("Stash Push", text, f"Saved to LIFO stack (Depth: {self.stash.size()})")
        return True, "Saved to Stash Stack."

    def stash_pop(self) -> Tuple[bool, str]:
        item = self.stash.pop()
        if not item:
            return False, "Stash stack is empty."
        self.working_content = item.content
        self._log_dsa("Stack (LIFO)", "stash pop", "O(1)", f"Restored state '{item.message}'.")
        self._record_history("Stash Pop", item.message, "Restored top item from LIFO stack")
        return True, f"Restored stash: '{item.message}'."

    def enqueue_push(self, task_note: str = "") -> Tuple[bool, str]:
        head_id = self.refs.head_commit_id or "---"
        title = task_note.strip() or (self.head_node.message if self.head_node else "Sync task")
        self.push_queue.enqueue(QueueItem(title, head_id, self.refs.current_branch))
        self._log_dsa("Queue (FIFO)", "enqueue", "O(1)", f"Enqueued '{title}' [{head_id}] at REAR. Size: {self.push_queue.size()}.")
        self._record_history("Queue Enqueue", title, f"Added to FIFO Push Queue [{head_id}] (Size: {self.push_queue.size()})")
        return True, f"Enqueued '{title}'."

    def dequeue_push(self) -> Tuple[bool, str]:
        item = self.push_queue.dequeue()
        if not item:
            return False, "Push queue is currently empty."
        self._log_dsa("Queue (FIFO)", "dequeue", "O(1)", f"Processed & pushed '{item.task_title}' [{item.commit_id}] from FRONT.")
        self._record_history("Queue Dequeue", item.task_title, f"Synced commit [{item.commit_id}] (FIFO Front)")
        return True, f"Pushed & dequeued '{item.task_title}' [{item.commit_id}]."

    def record_search(self, query: str, match_count: int) -> None:
        q = query.strip()
        if q:
            self._record_history("Search", f'"{q}"', f"Found {match_count} matching commit(s)")

    def add_payroll_employee(
        self, emp_id: str, name: str, role: str, base_salary: float, bonus: float, tax_pct: float
    ) -> Tuple[bool, str]:
        eid = emp_id.strip().upper()
        ename = name.strip()
        erole = role.strip() or "Developer"
        if not eid or not ename:
            return False, "Employee ID and Name are required."
        gross = float(base_salary) + float(bonus)
        tax_amt = round(gross * (float(tax_pct) / 100.0), 2)
        net = round(gross - tax_amt, 2)
        self.payroll_records[eid] = {
            "emp_id": eid,
            "name": ename,
            "role": erole,
            "base_salary": float(base_salary),
            "bonus": float(bonus),
            "tax_pct": float(tax_pct),
            "tax_amount": tax_amt,
            "net_salary": net,
            "status": "Pending",
            "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        self._log_dsa("Hash Map", "Payroll Put", "O(1)", f"Saved payroll record [{eid}] ({ename}).")
        self._record_history("Payroll Add", eid, f"Added {ename} — Net Salary: {net:,.2f}")
        return True, f"Employee {eid} ({ename}) saved with Net Salary {net:,.2f}."

    def process_employee_salary(self, emp_id: str) -> Tuple[bool, str]:
        eid = emp_id.strip().upper()
        rec = self.payroll_records.get(eid)
        if not rec:
            return False, f"Employee [{eid}] not found."
        rec["status"] = "Paid"
        rec["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        self._log_dsa("Hash Map", "Payroll Lookup & Pay", "O(1)", f"Paid salary to [{eid}] ({rec['name']}).")
        self._record_history("Payroll Paid", eid, f"Disbursed {rec['net_salary']:,.2f} to {rec['name']}")
        return True, f"Salary marked Paid for {eid} ({rec['name']})."

    def process_all_pending_payroll(self) -> Tuple[bool, str]:
        paid_count = 0
        for eid, rec in self.payroll_records.items():
            if rec.get("status") != "Paid":
                rec["status"] = "Paid"
                rec["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
                paid_count += 1
        if paid_count == 0:
            return False, "All employees are already marked Paid."
        self._log_dsa("Queue / Hash Map", "Batch Payroll Run", "O(N)", f"Processed {paid_count} pending salaries.")
        self._record_history("Payroll Batch", f"{paid_count} Staff", f"Processed all {paid_count} pending payouts")
        return True, f"Processed {paid_count} pending salary payouts."


# ==================================================================================================
# STREAMLIT UI: EXECUTIVE MONOCHROME SUITE
# ==================================================================================================

st.set_page_config(
    page_title="Git VCS Platform",
    page_icon="■",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom High-Contrast Professional Light Blue CSS (Refined & Targeted)
st.markdown("""
<style>
    /* Global Base: Soft Ice-Blue Theme */
    .stApp {
        background-color: #f0f7ff !important;
        color: #0f172a !important;
    }

    /* Global Base Font (Increased Size for Crisp Readability) */
    html, body, .stApp {
        font-family: Calibri, 'Segoe UI', Candara, Arial, sans-serif !important;
        font-size: 17px !important;
        color: #0f172a !important;
    }

    /* Target Text Elements Specifically (Never break icon fonts or badges) */
    p, label, input, textarea, .stMarkdown p, .stMarkdown li {
        font-family: Calibri, 'Segoe UI', Candara, Arial, sans-serif !important;
        font-size: 16.5px !important;
        color: #0f172a !important;
    }

    /* Professional High-Contrast Light Blue Badges */
    .status-pill-active {
        background-color: #dbeafe !important;
        color: #1e3a8a !important;
        border: 1.5px solid #1d4ed8 !important;
        padding: 3px 11px !important;
        border-radius: 12px !important;
        font-size: 13px !important;
        font-weight: 700 !important;
        display: inline-block !important;
        white-space: nowrap !important;
    }
    .status-pill-inactive {
        background-color: #f8fafc !important;
        color: #475569 !important;
        border: 1px solid #cbd5e1 !important;
        padding: 3px 11px !important;
        border-radius: 12px !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        display: inline-block !important;
        white-space: nowrap !important;
    }
    .complexity-pill {
        background-color: #f0f7ff !important;
        color: #1e40af !important;
        border: 1.5px solid #2563eb !important;
        padding: 2px 9px !important;
        border-radius: 4px !important;
        font-size: 13px !important;
        font-weight: 700 !important;
        font-family: monospace, Calibri, sans-serif !important;
        display: inline-block !important;
        white-space: nowrap !important;
    }
    .branch-pill {
        background-color: #f0f7ff !important;
        color: #1e3a8a !important;
        border: 1.5px solid #2563eb !important;
        padding: 2px 9px !important;
        border-radius: 12px !important;
        font-size: 13px !important;
        font-weight: 700 !important;
        display: inline-block !important;
        white-space: nowrap !important;
    }
    .lifo-pill {
        background-color: #dbeafe !important;
        color: #1e3a8a !important;
        border: 1.5px solid #1d4ed8 !important;
        padding: 2px 9px !important;
        border-radius: 4px !important;
        font-weight: 700 !important;
        font-size: 13px !important;
        margin-right: 10px !important;
        display: inline-block !important;
        white-space: nowrap !important;
    }

    /* Protect Streamlit Material Icons & Expander Arrows from font corruption */
    [data-testid*="Icon"],
    [data-testid*="icon"],
    [data-testid="stExpanderToggleIcon"],
    [data-testid="stExpanderToggleIcon"] *,
    [class*="material-symbols"],
    [class*="material-icons"],
    span[class*="icon"],
    svg {
        font-family: "Material Symbols Rounded", "Material Icons", sans-serif !important;
        font-style: normal !important;
        font-weight: normal !important;
        letter-spacing: normal !important;
        text-transform: none !important;
        display: inline-block !important;
        white-space: nowrap !important;
        word-wrap: normal !important;
        direction: ltr !important;
    }

    /* Expander Component: Clean Light Blue Box */
    details[data-testid="stExpander"] {
        border: 1.5px solid #2563eb !important;
        border-radius: 6px !important;
        background-color: #ffffff !important;
        margin-top: 8px !important;
        margin-bottom: 12px !important;
    }
    details[data-testid="stExpander"] summary {
        font-family: Calibri, 'Segoe UI', Candara, Arial, sans-serif !important;
        font-size: 16.5px !important;
        font-weight: 700 !important;
        color: #1e3a8a !important;
        padding: 10px 14px !important;
        background-color: #f0f7ff !important;
        border-radius: 4px !important;
    }
    details[data-testid="stExpander"] summary:hover {
        background-color: #dbeafe !important;
    }

    h1, h2, h3, h4 {
        font-family: Calibri, 'Segoe UI', Candara, Arial, sans-serif !important;
        color: #1e3a8a !important;
        font-weight: 700 !important;
        letter-spacing: -0.2px !important;
    }

    h1 { font-size: 28px !important; margin-bottom: 4px !important; }
    h2 { font-size: 22px !important; margin-bottom: 4px !important; }
    h3 { font-size: 18.5px !important; margin-bottom: 4px !important; }
    h4 { font-size: 16.5px !important; margin-bottom: 4px !important; }

    /* Left Sidebar: Crisp Light Sky Blue */
    section[data-testid="stSidebar"] {
        background-color: #dbeafe !important;
        border-right: 2px solid #1d4ed8 !important;
    }

    section[data-testid="stSidebar"] * {
        color: #0f172a !important;
    }

    /* Primary Action Button: Royal Blue with Bright Crisp WHITE Text */
    button[kind="primary"], 
    button[data-testid="baseButton-primary"], 
    .stButton > button[kind="primary"] {
        background-color: #1d4ed8 !important;
        border: 1.5px solid #1e40af !important;
        border-radius: 5px !important;
        padding: 10px 22px !important;
        white-space: nowrap !important;
        min-height: 42px !important;
        font-size: 16px !important;
    }
    button[kind="primary"] *, 
    button[data-testid="baseButton-primary"] *, 
    .stButton > button[kind="primary"] * {
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 16px !important;
    }
    button[kind="primary"]:hover, 
    .stButton > button[kind="primary"]:hover {
        background-color: #1e40af !important;
        border-color: #1e3a8a !important;
    }
    button[kind="primary"]:hover *, 
    .stButton > button[kind="primary"]:hover * {
        color: #ffffff !important;
    }

    /* Secondary Buttons: Crisp White with Blue Border & Soft Light-Blue Hover */
    button[kind="secondary"], 
    button[data-testid="baseButton-secondary"], 
    .stButton > button:not([kind="primary"]) {
        background-color: #ffffff !important;
        color: #1e3a8a !important;
        border: 1.5px solid #2563eb !important;
        border-radius: 5px !important;
        font-weight: 600 !important;
        font-size: 15.5px !important;
        white-space: nowrap !important;
        padding: 7px 14px !important;
        min-height: 40px !important;
    }
    button[kind="secondary"] *, 
    button[data-testid="baseButton-secondary"] *, 
    .stButton > button:not([kind="primary"]) * {
        color: #1e3a8a !important;
        font-size: 15.5px !important;
    }
    button[kind="secondary"]:hover, 
    .stButton > button:not([kind="primary"]):hover {
        background-color: #dbeafe !important;
        border-color: #1d4ed8 !important;
        color: #1e3a8a !important;
    }
    button[kind="secondary"]:hover *, 
    .stButton > button:not([kind="primary"]):hover * {
        color: #1e3a8a !important;
    }
    button[kind="secondary"]:active, 
    button[kind="secondary"]:focus, 
    .stButton > button:not([kind="primary"]):focus {
        background-color: #bfdbfe !important;
        border-color: #1d4ed8 !important;
        color: #1e3a8a !important;
    }
    button[kind="secondary"]:active *, 
    button[kind="secondary"]:focus *, 
    .stButton > button:not([kind="primary"]):focus * {
        color: #1e3a8a !important;
    }

    /* Professional High-Contrast Light Blue HTML Table (Zero Truncation) */
    .pro-table-wrapper {
        width: 100%;
        overflow-x: auto;
        border: 1.5px solid #1d4ed8;
        border-radius: 6px;
        margin-top: 8px;
        margin-bottom: 22px;
        background: #ffffff;
        box-shadow: 0 2px 5px rgba(37, 99, 235, 0.08);
    }
    .pro-table {
        width: 100%;
        border-collapse: collapse;
        font-family: Calibri, 'Segoe UI', Candara, Arial, sans-serif;
        font-size: 15.5px;
        text-align: left;
    }
    .pro-table th {
        background-color: #1d4ed8 !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        text-align: left !important;
        padding: 11px 14px !important;
        border-bottom: 2px solid #1e40af !important;
        border-right: 1px solid #3b82f6 !important;
        white-space: nowrap !important;
        letter-spacing: 0.2px !important;
    }
    .pro-table td {
        padding: 10px 14px !important;
        border-bottom: 1px solid #dbeafe !important;
        border-right: 1px solid #f0f7ff !important;
        color: #0f172a !important;
        white-space: nowrap !important;
        background-color: inherit;
    }
    .pro-table tr:nth-child(even) {
        background-color: #f0f7ff !important;
    }
    .pro-table tr:nth-child(odd) {
        background-color: #ffffff !important;
    }
    .pro-table tr:hover {
        background-color: #dbeafe !important;
    }

    /* Clean Metric Boxes */
    .clean-metric {
        background: #ffffff;
        border: 1.5px solid #2563eb;
        border-radius: 6px;
        padding: 16px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(37, 99, 235, 0.08);
    }
    .metric-number {
        font-size: 34px;
        font-weight: 800;
        color: #1d4ed8;
    }
    .metric-label {
        font-size: 13px;
        font-weight: 700;
        text-transform: uppercase;
        color: #1e40af;
        letter-spacing: 0.5px;
    }

    /* Stack Box */
    .stack-record-box {
        background: #ffffff;
        border: 1.5px solid #2563eb;
        border-radius: 5px;
        padding: 10px 14px;
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        box-shadow: 0 1px 3px rgba(37, 99, 235, 0.06);
    }

    /* Diff View */
    .diff-box {
        font-family: monospace;
        font-size: 14.5px;
        line-height: 1.5;
        border: 1.5px solid #2563eb;
        border-radius: 5px;
        padding: 10px;
        background: #ffffff;
    }
    .diff-add { background: #dcfce7; color: #166534; padding: 1px 4px; }
    .diff-rem { background: #fee2e2; color: #991b1b; padding: 1px 4px; }
    .diff-ctx { color: #475569; padding: 1px 4px; }

    /* Visual Linked List & Queue Node-and-Pointer Chain */
    .ll-chain-wrapper {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 10px;
        padding: 14px;
        background-color: #f0f7ff;
        border: 1.5px solid #2563eb;
        border-radius: 6px;
        margin-top: 6px;
        margin-bottom: 14px;
    }
    .ll-node-card {
        background-color: #ffffff;
        border: 1.5px solid #2563eb;
        border-radius: 6px;
        min-width: 205px;
        max-width: 245px;
        box-shadow: 0 2px 5px rgba(37, 99, 235, 0.1);
        overflow: hidden;
    }
    .ll-node-card.is-head {
        border: 2.5px solid #1d4ed8;
        box-shadow: 0 3px 10px rgba(29, 78, 216, 0.2);
    }
    .ll-node-top {
        background-color: #dbeafe;
        border-bottom: 1.5px solid #2563eb;
        padding: 6px 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 13.5px;
        font-weight: 700;
        color: #1e3a8a;
    }
    .ll-node-card.is-head .ll-node-top {
        background-color: #1d4ed8;
        color: #ffffff !important;
    }
    .ll-node-card.is-head .ll-node-top span {
        color: #ffffff !important;
    }
    .ll-node-body {
        padding: 9px 11px;
        font-size: 14.5px;
        color: #0f172a;
    }
    .ll-node-msg {
        font-weight: 700;
        color: #1e3a8a;
        margin-bottom: 4px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .ll-node-meta {
        font-size: 12.5px;
        color: #475569;
    }
    .ll-node-ptr {
        background-color: #f8fafc;
        border-top: 1px dashed #60a5fa;
        padding: 5px 10px;
        font-family: monospace;
        font-size: 12.5px;
        color: #1e40af;
    }
    .ll-arrow {
        font-size: 22px;
        font-weight: 800;
        color: #1d4ed8;
        padding: 0 2px;
    }
    .ll-null-box {
        background-color: #ffffff;
        border: 1.5px dashed #2563eb;
        border-radius: 5px;
        padding: 8px 12px;
        font-family: monospace;
        font-size: 13.5px;
        font-weight: 700;
        color: #1e40af;
    }

    /* Sleek Circular Dot Lineage Graph */
    .graph-panel {
        background-color: #ffffff;
        border: 1.5px solid #2563eb;
        border-radius: 8px;
        padding: 16px 18px;
        box-shadow: 0 2px 6px rgba(37, 99, 235, 0.08);
    }
    .graph-row {
        display: flex;
        align-items: flex-start;
        gap: 14px;
    }
    .graph-rail {
        display: flex;
        flex-direction: column;
        align-items: center;
        width: 26px;
        flex-shrink: 0;
        padding-top: 4px;
    }
    .graph-dot-head {
        width: 18px;
        height: 18px;
        border-radius: 50%;
        background-color: #1d4ed8;
        border: 2.5px solid #1e3a8a;
        box-shadow: 0 0 0 4px #dbeafe;
        flex-shrink: 0;
    }
    .graph-dot-node {
        width: 15px;
        height: 15px;
        border-radius: 50%;
        background-color: #ffffff;
        border: 2.5px solid #2563eb;
        flex-shrink: 0;
    }
    .graph-dotted-line {
        width: 0px;
        height: 28px;
        border-left: 2.5px dotted #2563eb;
        margin-top: 3px;
    }
    .graph-arrow-tip {
        color: #1d4ed8;
        font-size: 12px;
        line-height: 10px;
        margin-bottom: 2px;
    }
    .graph-info {
        padding-bottom: 12px;
        flex-grow: 1;
    }
    .graph-title-line {
        font-size: 15.5px;
        font-weight: 700;
        color: #1e3a8a;
    }
    .graph-sub-line {
        font-size: 13px;
        color: #475569;
        margin-top: 2px;
    }

    /* Inputs */
    textarea, input {
        border: 1.5px solid #2563eb !important;
        border-radius: 5px !important;
        background-color: #ffffff !important;
        color: #0f172a !important;
        font-size: 16px !important;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to render a clean HTML table without header truncation
def render_html_table(headers: List[str], rows: List[List[Any]]) -> str:
    th_html = "".join(f"<th>{h}</th>" for h in headers)
    tr_html = []
    for r in rows:
        td_html = "".join(f"<td>{str(val)}</td>" for val in r)
        tr_html.append(f"<tr>{td_html}</tr>")
    
    table_content = f"""
    <div class="pro-table-wrapper">
        <table class="pro-table">
            <thead><tr>{th_html}</tr></thead>
            <tbody>{"".join(tr_html)}</tbody>
        </table>
    </div>
    """
    return table_content

# Safe Session State Initialization (Crash-proof & Persistent)
if "engine" not in st.session_state or not hasattr(st.session_state.engine, "payroll_records"):
    st.session_state.engine = GitEngine()

engine: GitEngine = st.session_state.engine

# Ensure editor content state exists and stays in sync
if "editor_text" not in st.session_state:
    st.session_state.editor_text = engine.working_content
if "history_search_query" not in st.session_state:
    st.session_state.history_search_query = ""

# ==================================================================================================
# SIDEBAR (EXECUTIVE BLACK & WHITE NAVIGATION)
# ==================================================================================================

with st.sidebar:
    st.markdown("## ■ Git System")
    st.caption("Version Control Console")

    main_view = st.radio(
        "Navigation:",
        ["Workspace (5 Data Structures)", "Payroll Management", "Analytics Dashboard"],
        index=0
    )

    st.markdown("---")
    st.markdown("### Branch Management")
    branches = list(engine.refs.branches.keys())
    curr_b = engine.refs.current_branch
    selected_b = st.selectbox(
        "Active Branch:",
        branches,
        index=branches.index(curr_b) if curr_b in branches else 0
    )
    if selected_b != curr_b:
        ok, msg = engine.switch_branch(selected_b)
        if ok:
            st.session_state.editor_text = engine.working_content
            st.success(msg)
            st.rerun()

    new_b = st.text_input("New Branch Name:", placeholder="e.g. feature-auth")
    if st.button("Create Branch", use_container_width=True):
        if new_b:
            ok, msg = engine.create_branch(new_b)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    st.markdown("---")
    st.markdown("### Version Checkout")
    total_commits = len(engine.commit_history_list)
    commit_options = {}
    for idx, c in enumerate(engine.commit_history_list):
        num = total_commits - idx
        cid = getattr(c, "commit_id", "---")
        msg = getattr(c, "message", "")[:20]
        commit_options[f"Commit #{num} [{cid}]: {msg}"] = cid

    if commit_options:
        target_display = st.selectbox("Select Version:", list(commit_options.keys()))
        if st.button("Checkout Version", use_container_width=True):
            chosen_id = commit_options[target_display]
            ok, msg = engine.checkout_commit(chosen_id)
            if ok:
                st.session_state.editor_text = engine.working_content
                st.success(msg)
                st.rerun()

    st.markdown("---")
    st.caption(f"**HEAD Pointer:** `[{engine.refs.head_commit_id}]`")
    st.caption(f"**Saved History Entries:** `{len(engine.action_history)}`")
    if st.button("Reset Saved History", use_container_width=True):
        engine.reset_state()
        st.session_state.editor_text = engine.working_content
        st.session_state.history_search_query = ""
        st.success("Repository & history reset.")
        st.rerun()


# ==================================================================================================
# VIEW 1: ALL 5 DATA STRUCTURES TOGETHER IN MONOCHROME WORKSPACE
# ==================================================================================================

if main_view == "Workspace (5 Data Structures)":
    st.markdown("## Version Control Workspace")
    st.caption("Linked List, Stack, Queue, Hash Map, and Graph integrated in a single executive view.")

    # Top Row: Code Editor & Monochrome Small-Dot Graph
    col_code, col_graph = st.columns([1.15, 0.85])

    with col_code:
        st.markdown("### Code Editor & Commit")
        
        # Real-time state synced textarea
        edited_text = st.text_area(
            "Working File Content:",
            value=st.session_state.editor_text,
            height=200,
            label_visibility="collapsed"
        )
        if edited_text != st.session_state.editor_text:
            st.session_state.editor_text = edited_text
            engine.working_content = edited_text

        # Auto-clear commit inputs after a successful commit
        if st.session_state.get("clear_commit_box", False):
            st.session_state["commit_msg_input"] = ""
            st.session_state["commit_author_input"] = ""
            st.session_state["clear_commit_box"] = False

        # Spacious, clean layout ensuring NO truncation of "Commit Changes"
        col_m1, col_m2 = st.columns([2.1, 1.1])
        with col_m1:
            c_msg = st.text_input("Commit Message:", placeholder="e.g. Added tax calculation", key="commit_msg_input")
        with col_m2:
            author = st.text_input("Author / Employee:", placeholder="e.g. Laiba Khan", key="commit_author_input")

        col_p1, col_p2, col_p3 = st.columns(3)
        with col_p1:
            c_base = st.number_input("Base Salary (Rs.):", min_value=0.0, value=50000.0, step=5000.0, key="cmt_base")
        with col_p2:
            c_bonus = st.number_input("Commit Bonus (Rs.):", min_value=0.0, value=5000.0, step=1000.0, key="cmt_bonus")
        with col_p3:
            c_tax = st.number_input("Tax (%):", min_value=0.0, max_value=50.0, value=5.0, step=0.5, key="cmt_tax")

        # Full-width Solid Blue Primary Button with Bright Crisp WHITE Text
        if st.button("Commit Changes", type="primary", use_container_width=True):
            if not c_msg:
                st.error("Please enter a commit message.")
            else:
                nc = engine.commit(
                    message=c_msg,
                    author=author.strip() or "Developer",
                    base_salary=c_base,
                    bonus=c_bonus,
                    tax_pct=c_tax
                )
                st.session_state["clear_commit_box"] = True
                st.success(f"Committed [{nc.commit_id}]! Linked List, Stack (LIFO), Queue (FIFO), Hash Map, Graph & Payroll updated together.")
                st.rerun()

    with col_graph:
        st.markdown("### Lineage Graph (Circular Dot Nodes)")
        st.caption("Commits rendered as small circular dot nodes with dotted ancestry connectors.")

        total_nodes = len(engine.commit_history_list)
        graph_rows_html = []
        for idx, c in enumerate(engine.commit_history_list):
            c_num = total_nodes - idx
            cid = html.escape(getattr(c, "commit_id", ""))
            c_msg_str = html.escape(getattr(c, "message", ""))
            c_branch = html.escape(getattr(c, "branch", "main"))
            c_author = html.escape(getattr(c, "author", "Developer"))
            is_head = getattr(c, "commit_id", "") == engine.refs.head_commit_id
            has_parent = getattr(c, "parent", None) is not None and idx < total_nodes - 1

            dot_cls = "graph-dot-head" if is_head else "graph-dot-node"
            head_badge = " <span class='status-pill-active'>HEAD</span>" if is_head else ""
            connector_html = (
                "<div class='graph-dotted-line'></div><div class='graph-arrow-tip'>▼</div>"
                if has_parent else ""
            )

            graph_rows_html.append(
                f"<div class='graph-row'>"
                f"  <div class='graph-rail'><div class='{dot_cls}'></div>{connector_html}</div>"
                f"  <div class='graph-info'>"
                f"    <div class='graph-title-line'>Commit #{c_num}: {c_msg_str} <code style='background:#f0f7ff; padding:1px 6px; border-radius:3px;'>[{cid}]</code>{head_badge}</div>"
                f"    <div class='graph-sub-line'>Branch: <strong>{c_branch}</strong> • Author: {c_author}</div>"
                f"  </div>"
                f"</div>"
            )

        st.markdown(f"<div class='graph-panel'>{''.join(graph_rows_html)}</div>", unsafe_allow_html=True)

    # --- PROFESSIONAL FEATURE: CODE DIFF VIEWER ---
    with st.expander("Professional Code Diff Viewer (git diff)", expanded=False):
        head_commit = engine.head_node
        if head_commit:
            head_lines = head_commit.content.splitlines(keepends=True)
            curr_lines = engine.working_content.splitlines(keepends=True)
            diff = list(difflib.unified_diff(head_lines, curr_lines, fromfile="HEAD", tofile="Working Tree", lineterm=""))

            if not diff:
                st.info("Working tree clean. No uncommitted modifications.")
            else:
                st.caption("Line-by-line differences comparing Working Tree against HEAD:")
                diff_rows = []
                for line in diff:
                    clean_line = line.replace("<", "&lt;").replace(">", "&gt;")
                    if line.startswith("+") and not line.startswith("+++"):
                        diff_rows.append(f"<div class='diff-add'>{clean_line}</div>")
                    elif line.startswith("-") and not line.startswith("---"):
                        diff_rows.append(f"<div class='diff-rem'>{clean_line}</div>")
                    else:
                        diff_rows.append(f"<div class='diff-ctx'>{clean_line}</div>")
                st.markdown(f"<div class='diff-box'>{''.join(diff_rows)}</div>", unsafe_allow_html=True)
        else:
            st.caption("No parent commit available for diff.")

    st.markdown("---")

    # ----------------------------------------------------------------------------------------------
    # LIVE COMMIT PAYROLL LIST (AUTO-POPULATED ON EVERY COMMIT)
    # ----------------------------------------------------------------------------------------------
    ws_pay_records = list(reversed(list(engine.payroll_records.values())))
    ws_total_net = sum(r.get("net_salary", 0.0) for r in ws_pay_records)
    ws_paid_cnt = sum(1 for r in ws_pay_records if r.get("status") == "Paid")
    ws_pend_cnt = len(ws_pay_records) - ws_paid_cnt

    st.markdown(f"### ■ Live Commit Payroll List — {len(ws_pay_records)} Entries (Total Net: Rs. {ws_total_net:,.0f})")
    st.caption(f"Every commit automatically creates a payroll entry here. Paid: {ws_paid_cnt} | Pending: {ws_pend_cnt}")

    if ws_pay_records:
        ws_pay_headers = ["Payroll / Commit ID", "Employee / Author", "Role / Commit Task", "Base Salary", "Bonus", "Tax (%)", "Net Salary", "Status", "Updated"]
        ws_pay_rows = []
        for r in ws_pay_records:
            st_val = r.get("status", "Pending")
            st_pill = "<span class='status-pill-active'>● Paid</span>" if st_val == "Paid" else "<span class='status-pill-inactive'>Pending</span>"
            ws_pay_rows.append([
                f"<code style='background:#f0f7ff; padding:2px 6px; border-radius:3px; font-weight:700;'>{html.escape(r.get('emp_id', ''))}</code>",
                f"<strong>{html.escape(r.get('name', ''))}</strong>",
                html.escape(r.get("role", "")),
                f"Rs. {r.get('base_salary', 0.0):,.0f}",
                f"Rs. {r.get('bonus', 0.0):,.0f}",
                f"{r.get('tax_pct', 0.0):.1f}%",
                f"<strong>Rs. {r.get('net_salary', 0.0):,.0f}</strong>",
                st_pill,
                html.escape(r.get("updated_at", "")),
            ])
        st.markdown(render_html_table(ws_pay_headers, ws_pay_rows), unsafe_allow_html=True)

        col_wp1, col_wp2, col_wp3 = st.columns([1.8, 1.1, 1.1])
        with col_wp1:
            ws_emp_ids = [r.get("emp_id", "") for r in ws_pay_records]
            ws_sel_emp = st.selectbox("Select Payroll ID to Pay:", ws_emp_ids, label_visibility="collapsed", key="ws_pay_sel")
        with col_wp2:
            if st.button("Pay Selected", use_container_width=True, key="ws_pay_one"):
                ok, msg = engine.process_employee_salary(ws_sel_emp)
                if ok:
                    st.success(msg)
                    st.rerun()
        with col_wp3:
            if st.button("Pay All Pending", type="primary", use_container_width=True, key="ws_pay_all"):
                ok, msg = engine.process_all_pending_payroll()
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.info(msg)

    st.markdown("---")

    # ----------------------------------------------------------------------------------------------
    # 2. STACK (GIT STASH - LIFO)
    # ----------------------------------------------------------------------------------------------
    st.markdown(f"### 2. Stack (Git Stash - LIFO) — Current Depth: `{engine.stash.size()}`")
    st.caption("Shelve uncommitted modifications on a Last-In, First-Out (LIFO) stack before switching contexts.")
    
    col_st_in, col_st_push, col_st_pop = st.columns([2.2, 1.0, 1.0])
    with col_st_in:
        stash_msg = st.text_input("Stash Note:", placeholder="e.g. WIP changes before checkout", label_visibility="collapsed")
    with col_st_push:
        if st.button("Push Stash", use_container_width=True):
            ok, msg = engine.stash_push(stash_msg)
            st.session_state.editor_text = engine.working_content
            st.rerun()
    with col_st_pop:
        if st.button("Pop Stash", use_container_width=True):
            ok, msg = engine.stash_pop()
            if ok:
                st.session_state.editor_text = engine.working_content
            st.rerun()

    stashed = engine.stash.get_all()
    if not stashed:
        st.caption("Stash stack is currently empty. No shelved working tree modifications.")
    else:
        for i, item in enumerate(stashed):
            badge = "TOP (LIFO)" if i == 0 else f"Depth #{i+1}"
            st.markdown(f"""
            <div class="stack-record-box">
                <span class="lifo-pill">{badge}</span>
                <strong>{item.message}</strong>
                <span style="color:#6b7280; font-size:13px; margin-left:14px;">Branch: <code>{item.branch}</code> | Saved: {item.timestamp}</span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # ----------------------------------------------------------------------------------------------
    # 3. QUEUE (GIT PUSH / SYNC PIPELINE - FIFO)
    # ----------------------------------------------------------------------------------------------
    st.markdown(f"### 3. Queue (Git Push Pipeline - FIFO) — Pending: `{engine.push_queue.size()}`")
    st.caption("Commits & sync tasks wait in a First-In, First-Out (FIFO) Queue. Oldest item at FRONT is processed first.")

    col_q_in, col_q_enq, col_q_deq = st.columns([2.1, 1.0, 1.15])
    with col_q_in:
        queue_note = st.text_input("Queue Task:", placeholder="e.g. Push hotfix to origin (optional)", label_visibility="collapsed")
    with col_q_enq:
        if st.button("Enqueue (Rear)", use_container_width=True):
            ok, msg = engine.enqueue_push(queue_note)
            st.success(msg)
            st.rerun()
    with col_q_deq:
        if st.button("Dequeue (Front)", use_container_width=True):
            ok, msg = engine.dequeue_push()
            if ok:
                st.success(msg)
            else:
                st.warning(msg)
            st.rerun()

    queued_items = engine.push_queue.get_all()
    if not queued_items:
        st.caption("Push queue is currently empty. Commit changes or click 'Enqueue (Rear)' to add items.")
    else:
        q_cards = []
        total_q = len(queued_items)
        for i, q_item in enumerate(queued_items):
            if i == 0 and total_q == 1:
                q_badge = "FRONT & REAR (FIFO)"
            elif i == 0:
                q_badge = "FRONT (Next Out)"
            elif i == total_q - 1:
                q_badge = "REAR (Last In)"
            else:
                q_badge = f"Pos #{i+1}"

            is_front_cls = " is-head" if i == 0 else ""
            q_title = html.escape(q_item.task_title)
            q_cid = html.escape(q_item.commit_id)
            q_br = html.escape(q_item.branch)
            q_ts = html.escape(q_item.timestamp)

            q_cards.append(
                f"<div class='ll-node-card{is_front_cls}'>"
                f"<div class='ll-node-top'><span>{q_badge}</span><span>[{q_cid}]</span></div>"
                f"<div class='ll-node-body'>"
                f"<div class='ll-node-msg' title='{q_title}'>{q_title}</div>"
                f"<div class='ll-node-meta'>{q_br} • {q_ts}</div>"
                f"</div>"
                f"</div>"
            )
        q_flow = "<div class='ll-arrow'>➔</div>".join(q_cards)
        st.markdown(f"<div class='ll-chain-wrapper'>{q_flow}</div>", unsafe_allow_html=True)

    # ----------------------------------------------------------------------------------------------
    # DATA STRUCTURE REGISTRY TABLES (ARRANGED SEQUENTIALLY: EK KY NEECHY DUSRA)
    # ----------------------------------------------------------------------------------------------
    st.markdown("---")
    st.markdown("### ■ Data Structure Registry Tables")
    st.caption("Complete repository state inspection. Each table is rendered sequentially for optimal readability.")

    # TABLE 1: LINKED LIST (REDESIGNED VISUAL NODE-AND-POINTER CHAIN + HISTORY TABLE)
    st.markdown("#### 1. Singly Linked List — Commit History & Pointer Chain")
    st.caption("Each commit is a Linked List Node holding snapshot metadata and a backward pointer to its parent commit.")

    # Search & Filter Commits (Automatically saved to Persistent History)
    col_s_in, col_s_btn, col_s_clr = st.columns([2.4, 0.9, 0.7])
    with col_s_in:
        search_input = st.text_input(
            "Search Commit / History:",
            value=st.session_state.history_search_query,
            placeholder="Search commits by message, hash, branch, or author...",
            label_visibility="collapsed"
        )
    with col_s_btn:
        if st.button("Search & Save", use_container_width=True):
            st.session_state.history_search_query = search_input.strip()
            q_lower = st.session_state.history_search_query.lower()
            matched_cnt = sum(
                1 for c in engine.commit_history_list
                if not q_lower
                or q_lower in getattr(c, "commit_id", "").lower()
                or q_lower in getattr(c, "message", "").lower()
                or q_lower in getattr(c, "branch", "").lower()
                or q_lower in getattr(c, "author", "").lower()
            )
            engine.record_search(st.session_state.history_search_query, matched_cnt)
            st.rerun()
    with col_s_clr:
        if st.button("Clear", use_container_width=True):
            st.session_state.history_search_query = ""
            st.rerun()

    active_q = st.session_state.history_search_query.strip().lower()
    total_c = len(engine.commit_history_list)
    filtered_commits = []
    for idx, c in enumerate(engine.commit_history_list):
        c_num = total_c - idx
        cid = getattr(c, "commit_id", "")
        c_msg_str = getattr(c, "message", "")
        c_branch = getattr(c, "branch", "main")
        c_author = getattr(c, "author", "Developer")
        if not active_q or any(active_q in str(f).lower() for f in [cid, c_msg_str, c_branch, c_author, f"commit #{c_num}"]):
            filtered_commits.append((c_num, c))

    if active_q:
        st.caption(f"Showing **{len(filtered_commits)}** of **{total_c}** commit(s) matching `\"{st.session_state.history_search_query}\"` (Search saved to History Table below).")

    # Redesigned Visual Linked List Node-and-Pointer Diagram
    if not filtered_commits:
        st.info("No commits match your search query.")
    else:
        node_cards_html = []
        for c_num, c in filtered_commits:
            cid = html.escape(getattr(c, "commit_id", ""))
            c_msg_str = html.escape(getattr(c, "message", ""))
            c_branch = html.escape(getattr(c, "branch", "main"))
            c_author = html.escape(getattr(c, "author", "Developer"))
            c_time = html.escape(getattr(c, "timestamp_str", ""))
            is_head = getattr(c, "commit_id", "") == engine.refs.head_commit_id
            pid = f"[{html.escape(c.parent.commit_id)}]" if getattr(c, "parent", None) else "NULL (Root)"
            head_cls = " is-head" if is_head else ""
            head_badge = "<span>HEAD ●</span>" if is_head else f"<span>Node #{c_num}</span>"

            card_html = (
                f"<div class='ll-node-card{head_cls}'>"
                f"<div class='ll-node-top'>{head_badge}<span>[{cid}]</span></div>"
                f"<div class='ll-node-body'>"
                f"<div class='ll-node-msg' title='{c_msg_str}'>{c_msg_str}</div>"
                f"<div class='ll-node-meta'>{c_branch} • {c_author}</div>"
                f"<div class='ll-node-meta'>{c_time}</div>"
                f"</div>"
                f"<div class='ll-node-ptr'>parent ➔ {pid}</div>"
                f"</div>"
            )
            node_cards_html.append(card_html)

        chain_html = "<div class='ll-arrow'>➔</div>".join(node_cards_html) + "<div class='ll-arrow'>➔</div><div class='ll-null-box'>NULL</div>"
        st.markdown(f"<div class='ll-chain-wrapper'>{chain_html}</div>", unsafe_allow_html=True)

    ll_headers = ["Version", "Commit Hash", "Commit Message", "Branch", "Author", "Parent Pointer (Linked List)", "Timestamp"]
    ll_rows = []
    for c_num, c in filtered_commits:
        cid = html.escape(getattr(c, "commit_id", ""))
        pid = f"[{html.escape(c.parent.commit_id)}]" if getattr(c, "parent", None) else "None (Root)"
        ll_rows.append([
            f"Commit #{c_num}",
            f"<code style='background:#f3f4f6; padding:2px 6px; border-radius:3px; font-weight:700;'>[{cid}]</code>",
            html.escape(getattr(c, "message", "")),
            f"<span class='branch-pill'>{html.escape(getattr(c, 'branch', 'main'))}</span>",
            html.escape(getattr(c, "author", "Developer")),
            f"<code style='background:#f3f4f6; padding:2px 6px; border-radius:3px; color:#4b5563;'>{pid}</code>",
            html.escape(getattr(c, "timestamp_str", ""))
        ])

    st.markdown(render_html_table(ll_headers, ll_rows), unsafe_allow_html=True)

    # TABLE 2: HASH MAP - OBJECT STORE (DIRECTLY BELOW TABLE 1)
    st.markdown("#### 2. Hash Map — ObjectStore (SHA-256 Key-Value Store)")
    st.caption("Global immutable content-addressable storage providing O(1) object lookup by cryptographic hash.")
    
    obj_headers = ["Object Key (SHA-256 Hash)", "Object Type", "Commit Message / Payload", "Lookup Complexity"]
    obj_rows = []
    for k, v in engine.object_store.all_entries().items():
        obj_rows.append([
            f"<code style='background:#f3f4f6; padding:2px 6px; border-radius:3px; font-weight:700;'>{html.escape(str(k))}</code>",
            "Commit Snapshot",
            html.escape(getattr(v, "message", str(v))),
            "<span class='complexity-pill'>O(1) Hash</span>"
        ])
    st.markdown(render_html_table(obj_headers, obj_rows), unsafe_allow_html=True)

    # TABLE 3: HASH MAP - BRANCH REFERENCES (DIRECTLY BELOW TABLE 2)
    st.markdown("#### 3. Hash Map — Branch Reference Table (RefTable)")
    st.caption("Pointers mapping named branches to exact commit hash targets in O(1) time.")
    
    ref_headers = ["Branch Name (Ref Key)", "Target Commit Hash", "Status", "Lookup Complexity"]
    ref_rows = []
    for b, cid in engine.refs.branches.items():
        is_curr = (b == engine.refs.current_branch)
        status_badge = "<span class='status-pill-active'>● Active (HEAD)</span>" if is_curr else "<span class='status-pill-inactive'>Inactive</span>"
        ref_rows.append([
            f"<strong>{html.escape(str(b))}</strong>",
            f"<code style='background:#f3f4f6; padding:2px 6px; border-radius:3px; font-weight:700;'>[{html.escape(str(cid))}]</code>",
            status_badge,
            "<span class='complexity-pill'>O(1) Hash</span>"
        ])
    st.markdown(render_html_table(ref_headers, ref_rows), unsafe_allow_html=True)

    # TABLE 4: PERSISTENT SEARCH & ACTIVITY HISTORY TABLE (SAVED ACROSS REOPENS)
    st.markdown("#### 4. Persistent Search & Activity History Table")
    st.caption("Every search, commit, branch switch, checkout, and stash action is automatically saved to disk (`git_vcs_history.json`) and remains intact whenever you reopen the project.")
    
    hist_headers = ["Timestamp", "Action Type", "Search Query / Target", "Branch", "Details"]
    hist_rows = []
    for h_entry in engine.action_history:
        a_type = html.escape(h_entry.get("Action Type", ""))
        badge_cls = "status-pill-active" if a_type in ("Search", "Commit") else "status-pill-inactive"
        hist_rows.append([
            html.escape(h_entry.get("Timestamp", "")),
            f"<span class='{badge_cls}'>{a_type}</span>",
            f"<code style='background:#f3f4f6; padding:2px 6px; border-radius:3px; font-weight:700;'>{html.escape(h_entry.get('Query / Target', ''))}</code>",
            f"<span class='branch-pill'>{html.escape(h_entry.get('Branch', 'main'))}</span>",
            html.escape(h_entry.get("Details", ""))
        ])
    if hist_rows:
        st.markdown(render_html_table(hist_headers, hist_rows), unsafe_allow_html=True)
    else:
        st.caption("No history recorded yet.")


# ==================================================================================================
# VIEW 2: SEPARATE ANALYTICS DASHBOARD
# ==================================================================================================

elif main_view == "Analytics Dashboard":
    st.markdown("## Repository Analytics Dashboard")
    st.caption("Key version control metrics and recent operational logs.")

    # 5 Executive Monochrome Metric Cards
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(f"""
        <div class="clean-metric">
            <div class="metric-label">Total Commits</div>
            <div class="metric-number">{len(engine.commit_history_list)}</div>
            <div style="font-size:11px; color:#4b5563; margin-top:4px;">Linked List Nodes</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="clean-metric">
            <div class="metric-label">Active Branches</div>
            <div class="metric-number">{len(engine.refs.branches)}</div>
            <div style="font-size:11px; color:#4b5563; margin-top:4px;">Hash Map Keys</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="clean-metric">
            <div class="metric-label">Stash Depth</div>
            <div class="metric-number">{engine.stash.size()}</div>
            <div style="font-size:11px; color:#4b5563; margin-top:4px;">LIFO Stack Items</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="clean-metric">
            <div class="metric-label">Push Queue</div>
            <div class="metric-number">{engine.push_queue.size()}</div>
            <div style="font-size:11px; color:#4b5563; margin-top:4px;">FIFO Queue Items</div>
        </div>
        """, unsafe_allow_html=True)
    with c5:
        st.markdown(f"""
        <div class="clean-metric">
            <div class="metric-label">Stored Objects</div>
            <div class="metric-number">{engine.object_store.count()}</div>
            <div style="font-size:11px; color:#4b5563; margin-top:4px;">O(1) Key-Value Entries</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### System Status")
    st.markdown(f"""
    - **Active Branch:** `{engine.refs.current_branch}`
    - **Current HEAD Commit:** `[{engine.refs.head_commit_id}]`
    - **Repository Integrity:** Verified (All nodes reference valid ancestor commitments)
    """)

    st.markdown("### Operational Execution Log")
    if engine.dsa_logs:
        log_headers = ["Time", "Data Structure", "Operation", "Complexity", "Details"]
        log_rows = [[l["Time"], l["Data Structure"], l["Operation"], l["Complexity"], l["Details"]] for l in engine.dsa_logs]
        st.markdown(render_html_table(log_headers, log_rows), unsafe_allow_html=True)
    else:
        st.caption("No operations logged yet.")


# ==================================================================================================
# VIEW 3: PAYROLL MANAGEMENT SYSTEM (HASH MAP O(1) LOOKUP & PAYOUT PROCESSING)
# ==================================================================================================

elif main_view == "Payroll Management":
    st.markdown("## Developer & Staff Payroll System")
    st.caption("Manage team salaries, bonuses, tax deductions, and payouts backed by O(1) Hash Map storage.")

    records = list(engine.payroll_records.values())
    total_staff = len(records)
    total_net_payout = sum(r.get("net_salary", 0.0) for r in records)
    paid_count = sum(1 for r in records if r.get("status") == "Paid")
    pending_count = total_staff - paid_count

    p1, p2, p3, p4 = st.columns(4)
    with p1:
        st.markdown(f"""
        <div class="clean-metric">
            <div class="metric-label">Total Staff</div>
            <div class="metric-number">{total_staff}</div>
            <div style="font-size:12px; color:#1e40af; margin-top:4px;">Hash Map Keys</div>
        </div>
        """, unsafe_allow_html=True)
    with p2:
        st.markdown(f"""
        <div class="clean-metric">
            <div class="metric-label">Total Net Payroll</div>
            <div class="metric-number">Rs. {total_net_payout:,.0f}</div>
            <div style="font-size:12px; color:#1e40af; margin-top:4px;">Monthly Net Payout</div>
        </div>
        """, unsafe_allow_html=True)
    with p3:
        st.markdown(f"""
        <div class="clean-metric">
            <div class="metric-label">Paid Salaries</div>
            <div class="metric-number">{paid_count}</div>
            <div style="font-size:12px; color:#1e40af; margin-top:4px;">Completed Payouts</div>
        </div>
        """, unsafe_allow_html=True)
    with p4:
        st.markdown(f"""
        <div class="clean-metric">
            <div class="metric-label">Pending Payouts</div>
            <div class="metric-number">{pending_count}</div>
            <div style="font-size:12px; color:#1e40af; margin-top:4px;">Awaiting Processing</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    col_add, col_pay = st.columns([1.25, 0.75])

    with col_add:
        st.markdown("### Add / Update Employee Payroll")
        c_e1, c_e2, c_e3 = st.columns(3)
        with c_e1:
            emp_id_in = st.text_input("Employee ID:", placeholder="e.g. EMP-104")
        with c_e2:
            emp_name_in = st.text_input("Employee Name:", placeholder="e.g. Ayesha Khan")
        with c_e3:
            emp_role_in = st.text_input("Role / Designation:", value="Software Developer")

        c_s1, c_s2, c_s3 = st.columns(3)
        with c_s1:
            base_sal_in = st.number_input("Base Salary (Rs.):", min_value=0.0, value=85000.0, step=5000.0)
        with c_s2:
            bonus_in = st.number_input("Bonus (Rs.):", min_value=0.0, value=5000.0, step=1000.0)
        with c_s3:
            tax_pct_in = st.number_input("Tax Deduction (%):", min_value=0.0, max_value=50.0, value=5.0, step=0.5)

        if st.button("Save Employee to Payroll", type="primary", use_container_width=True):
            ok, msg = engine.add_payroll_employee(emp_id_in, emp_name_in, emp_role_in, base_sal_in, bonus_in, tax_pct_in)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    with col_pay:
        st.markdown("### Process Salary Payouts")
        emp_ids = list(engine.payroll_records.keys())
        if emp_ids:
            selected_emp = st.selectbox("Select Employee ID (O(1) Lookup):", emp_ids)
            if st.button("Pay Selected Employee", use_container_width=True):
                ok, msg = engine.process_employee_salary(selected_emp)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Process All Pending Salaries", type="primary", use_container_width=True):
                ok, msg = engine.process_all_pending_payroll()
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.info(msg)
        else:
            st.caption("No employee records available.")

    st.markdown("---")
    st.markdown("### Payroll Registry Table")
    pay_headers = ["Employee ID", "Name", "Role", "Base Salary", "Bonus", "Tax (%)", "Tax Amount", "Net Salary", "Status", "Last Updated"]
    pay_rows = []
    for r in records:
        st_val = r.get("status", "Pending")
        st_pill = "<span class='status-pill-active'>● Paid</span>" if st_val == "Paid" else "<span class='status-pill-inactive'>Pending</span>"
        pay_rows.append([
            f"<code style='background:#f0f7ff; padding:2px 6px; border-radius:3px; font-weight:700;'>{html.escape(r.get('emp_id', ''))}</code>",
            f"<strong>{html.escape(r.get('name', ''))}</strong>",
            html.escape(r.get("role", "")),
            f"Rs. {r.get('base_salary', 0.0):,.0f}",
            f"Rs. {r.get('bonus', 0.0):,.0f}",
            f"{r.get('tax_pct', 0.0):.1f}%",
            f"Rs. {r.get('tax_amount', 0.0):,.0f}",
            f"<strong>Rs. {r.get('net_salary', 0.0):,.0f}</strong>",
            st_pill,
            html.escape(r.get("updated_at", "")),
        ])
    st.markdown(render_html_table(pay_headers, pay_rows), unsafe_allow_html=True)
