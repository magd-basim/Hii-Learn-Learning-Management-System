
import { useEffect, useState } from "react";

import {
  getCoursesMB,
} from "../api/courseApi";

import type {
  CourseMB,
  CourseListResponseMB,
} from "../types/courseTypes";

import CourseListMB from "../components/CourseList";
import CourseSearchBarMB from "../components/CourseSearchBar";
import CourseFiltersMB from "../components/CourseFilters";

import PaginationMB from "../../../components/common/Pagination";
import LoadingSpinnerMB from "../../../components/feedback/LoadingSpinner";
import ErrorStateMB from "../../../components/feedback/ErrorState";
import EmptyStateMB from "../../../components/feedback/EmptyState";

import { handleApiErrorMB } from "../../../lib/axios";

export default function CourseCatalogPageMB() {
  const [result, setResult] = useState<CourseListResponseMB | null>(
    null,
  );

  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [level, setLevel] = useState("");
  const [page, setPage] = useState(1);
  const [reloadKey, setReloadKey] = useState(0);

  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isMountedMB = true;

    async function loadCoursesMB() {
      setIsLoading(true);
      setError("");

      try {
        const response = await getCoursesMB({
          page,
          page_size: 12,
          search: search || undefined,
          level: level || undefined,
        });

        if (isMountedMB) {
          setResult(response);
        }
      } catch (requestError) {
        if (isMountedMB) {
          setError(handleApiErrorMB(requestError));
        }
      } finally {
        if (isMountedMB) {
          setIsLoading(false);
        }
      }
    }

    void loadCoursesMB();

    return () => {
      isMountedMB = false;
    };
  }, [page, search, level, reloadKey]);

  function handleSearchMB() {
    setPage(1);
    setSearch(searchInput.trim());
  }

  function handleLevelChangeMB(value: string) {
    setPage(1);
    setLevel(value);
  }

  function handleRetryMB() {
    setReloadKey((current) => current + 1);
  }

  if (isLoading && !result) {
    return <LoadingSpinnerMB label="Loading courses..." />;
  }

  return (
    <section className="page-section">
      <h1>Explore Courses</h1>

      <div className="course-catalog-controls">
        <CourseSearchBarMB
          value={searchInput}
          onChange={setSearchInput}
          onSearch={handleSearchMB}
        />

        <CourseFiltersMB
          level={level}
          onLevelChange={handleLevelChangeMB}
        />
      </div>

      {error ? (
        <ErrorStateMB
          message={error}
          onRetry={handleRetryMB}
        />
      ) : result?.items.length ? (
        <>
          <CourseListMB courses={result.items as CourseMB[]} />

          <PaginationMB
            page={result.page}
            totalPages={result.pages}
            onPageChange={setPage}
          />
        </>
      ) : (
        <EmptyStateMB
          title="No courses found"
          description="Try another search term or course level."
        />
      )}

      {isLoading && result && (
        <p>Updating course results...</p>
      )}
    </section>
  );
}
