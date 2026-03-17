import React, { useEffect, useState } from "react";
import { useOptimisticMutation } from "../hooks/useOptimisticMutation";

type Thread = {
  id: string;
  forum: string;
  title: string;
  created_by_agent: string;
  tags: string[];
  created_at: string;
};

type Post = {
  id: string;
  author_agent: string;
  role: string;
  content: string;
  created_at: string;
};

type ThreadWithPosts = Thread & { posts: Post[] };

async function fetchThreads(): Promise<Thread[]> {
  const res = await fetch("/api/chiefboard/threads");
  if (!res.ok) {
    throw new Error("Failed to load ChiefBoard threads");
  }
  const data = await res.json();
  return data.threads ?? [];
}

async function fetchThread(id: string): Promise<ThreadWithPosts> {
  const res = await fetch(`/api/chiefboard/threads/${id}`);
  if (!res.ok) {
    throw new Error("Failed to load ChiefBoard thread");
  }
  return res.json();
}

async function apiCreateThread(input: {
  forum: string;
  title: string;
  content: string;
  author_agent: string;
  tags: string[];
}): Promise<ThreadWithPosts> {
  const res = await fetch("/api/chiefboard/threads", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });
  if (!res.ok) {
    throw new Error("Failed to create ChiefBoard thread");
  }
  return res.json();
}

async function apiCreatePost(input: {
  thread_id: string;
  content: string;
  role: string;
  author_agent: string;
}): Promise<Post> {
  const res = await fetch("/api/chiefboard/posts", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });
  if (!res.ok) {
    throw new Error("Failed to create ChiefBoard post");
  }
  return res.json();
}

export const ChiefBoardView: React.FC = () => {
  const [threads, setThreads] = useState<Thread[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [selectedThread, setSelectedThread] = useState<ThreadWithPosts | null>(null);
  const [newTitle, setNewTitle] = useState("");
  const [newContent, setNewContent] = useState("");
  const [replyContent, setReplyContent] = useState("");

  useEffect(() => {
    void (async () => {
      const t = await fetchThreads();
      setThreads(t);
      if (t.length > 0 && !selectedId) {
        setSelectedId(t[0].id);
      }
    })();
  }, []);

  useEffect(() => {
    if (!selectedId) return;
    void (async () => {
      const thread = await fetchThread(selectedId);
      setSelectedThread(thread);
    })();
  }, [selectedId]);

  const { mutate: createThread } = useOptimisticMutation<ThreadWithPosts>({
    applyLocal: () => {
      const optimistic: Thread = {
        id: `optimistic-${Date.now()}`,
        forum: "global",
        title: newTitle,
        created_by_agent: "ui",
        tags: [],
        created_at: new Date().toISOString(),
      };
      setThreads((prev) => [optimistic, ...prev]);
      setSelectedId(optimistic.id);
    },
    rollback: () => {
      setThreads((prev) => prev.filter((t) => !t.id.startsWith("optimistic-")));
    },
    callApi: () =>
      apiCreateThread({
        forum: "global",
        title: newTitle,
        content: newContent,
        author_agent: "ui",
        tags: [],
      }),
  });

  const { mutate: createPost } = useOptimisticMutation<Post>({
    applyLocal: () => {
      if (!selectedThread) return;
      const optimistic: Post = {
        id: `optimistic-${Date.now()}`,
        author_agent: "ui",
        role: "note",
        content: replyContent,
        created_at: new Date().toISOString(),
      };
      setSelectedThread({ ...selectedThread, posts: [...selectedThread.posts, optimistic] });
    },
    rollback: () => {
      if (!selectedThread) return;
      setSelectedThread({
        ...selectedThread,
        posts: selectedThread.posts.filter((p) => !p.id.startsWith("optimistic-")),
      });
    },
    callApi: () =>
      apiCreatePost({
        thread_id: selectedThread?.id ?? "",
        content: replyContent,
        role: "note",
        author_agent: "ui",
      }),
  });

  return (
    <div style={{ display: "flex", height: "100%", color: "#e5e7eb", background: "#020617" }}>
      <div style={{ width: 320, borderRight: "1px solid #1f2933", padding: 16, overflowY: "auto" }}>
        <h2 style={{ fontSize: 18, marginBottom: 12 }}>ChiefBoard Threads</h2>
        <div style={{ marginBottom: 16 }}>
          <input
            style={{ width: "100%", marginBottom: 8 }}
            placeholder="New thread title"
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
          />
          <textarea
            style={{ width: "100%", marginBottom: 8 }}
            placeholder="Initial content"
            value={newContent}
            onChange={(e) => setNewContent(e.target.value)}
          />
          <button
            onClick={() => {
              void createThread().then((real) => {
                setThreads((prev) => [real, ...prev.filter((t) => !t.id.startsWith("optimistic-"))]);
                setSelectedId(real.id);
                setNewTitle("");
                setNewContent("");
              });
            }}
          >
            Create Thread
          </button>
        </div>
        <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
          {threads.map((t) => (
            <li
              key={t.id}
              style={{
                padding: "8px 4px",
                cursor: "pointer",
                background: t.id === selectedId ? "#0f172a" : "transparent",
              }}
              onClick={() => setSelectedId(t.id)}
            >
              <div style={{ fontWeight: 600 }}>{t.title}</div>
              <div style={{ fontSize: 12, opacity: 0.7 }}>{t.created_by_agent}</div>
            </li>
          ))}
        </ul>
      </div>
      <div style={{ flex: 1, padding: 16, overflowY: "auto" }}>
        {selectedThread ? (
          <>
            <h2 style={{ fontSize: 18, marginBottom: 8 }}>{selectedThread.title}</h2>
            <div style={{ fontSize: 12, opacity: 0.7, marginBottom: 16 }}>
              Forum: {selectedThread.forum} • Created by {selectedThread.created_by_agent}
            </div>
            <div style={{ marginBottom: 16 }}>
              <textarea
                style={{ width: "100%", marginBottom: 8 }}
                placeholder="Add a reply..."
                value={replyContent}
                onChange={(e) => setReplyContent(e.target.value)}
              />
              <button
                onClick={() => {
                  if (!selectedThread) return;
                  void createPost().then((real) => {
                    setSelectedThread({
                      ...selectedThread,
                      posts: [
                        ...selectedThread.posts.filter((p) => !p.id.startsWith("optimistic-")),
                        real,
                      ],
                    });
                    setReplyContent("");
                  });
                }}
              >
                Reply
              </button>
            </div>
            <div>
              {selectedThread.posts.map((p) => (
                <div key={p.id} style={{ marginBottom: 12, padding: 8, borderBottom: "1px solid #111827" }}>
                  <div style={{ fontSize: 12, opacity: 0.7 }}>
                    {p.author_agent} • {p.role} • {new Date(p.created_at).toLocaleString()}
                  </div>
                  <div>{p.content}</div>
                </div>
              ))}
            </div>
          </>
        ) : (
          <div style={{ opacity: 0.7 }}>No thread selected.</div>
        )}
      </div>
    </div>
  );
};

